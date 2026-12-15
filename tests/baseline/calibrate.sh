#!/usr/bin/env bash
# calibrate.sh <case-dir> [judge-model]
#
# Proves a case's graders can tell a near-miss from a correct answer.
# Every non-tool_used grader must FAIL on calibration/bad.md and PASS on
# calibration/good.md. Exit 0 only when that holds for every grader.
# Fails closed: anything missing, empty, unparsable or unmeasured is exit 1.
# An llm grader's result is measured only when it carries judge votes and its
# evidence contains that side's calibration text (whitespace normalised); a
# FAIL without both is unmeasured, not a FAIL.
# CAL_RESULTS=<results.json> grades that file instead of running the eval.
set -euo pipefail

fail() { echo "calibrate: FAIL: $*" >&2; exit 1; }

[[ $# -ge 1 && $# -le 2 ]] || { echo "usage: $0 <case-dir> [judge-model]" >&2; exit 2; }
command -v jq >/dev/null || fail "jq not found"
if [[ -n "${CAL_RESULTS:-}" ]]; then
  CAL_RESULTS="$(realpath -e "$CAL_RESULTS" 2>/dev/null)" || fail "CAL_RESULTS not found"
else
  command -v claude >/dev/null || fail "claude not found"
fi

CASE_DIR="$(cd "$1" 2>/dev/null && pwd)" || fail "case dir not found: $1"
JUDGE="${2:-sonnet}"
RUN_MODEL="${CAL_MODEL:-haiku}"
CASE_NAME="$(basename "$CASE_DIR")"

# The plugin root is two levels above this script (tests/baseline/).
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
# --eval-dir must be relative, plain names, no leading dot or underscore.
RUN_REL="tests/baseline/calibration-run/${CASE_NAME}"
RUN_DIR="$ROOT/$RUN_REL"

BAD="$CASE_DIR/calibration/bad.md"
GOOD="$CASE_DIR/calibration/good.md"
[[ -s "$BAD" ]] || fail "missing or empty calibration/bad.md in $CASE_DIR"
[[ -s "$GOOD" ]] || fail "missing or empty calibration/good.md in $CASE_DIR"
[[ -d "$CASE_DIR/graders" ]] || fail "no graders/ directory in $CASE_DIR"

rm -rf "$RUN_DIR"
trap '[[ "${CAL_KEEP:-0}" == 1 ]] || rm -rf "$ROOT/tests/baseline/calibration-run"' EXIT

# Collect every grader except tool_used ones, with its type.
GRADERS=(); TYPES=()
for g in "$CASE_DIR"/graders/*.md; do
  [[ -f "$g" ]] || continue
  if grep -Eq '^type:[[:space:]]*tool_used[[:space:]]*$' "$g"; then continue; fi
  GRADERS+=("$(basename "$g" .md)")
  if grep -Eq '^type:[[:space:]]*llm[[:space:]]*$' "$g"; then TYPES+=(llm); else TYPES+=(other); fi
done
[[ ${#GRADERS[@]} -gt 0 ]] || fail "no non-tool_used graders in $CASE_DIR"

# Build one echo case per answer; each carries a copy of the graders.
for side in bad good; do
  src="$BAD"; [[ "$side" == good ]] && src="$GOOD"
  mkdir -p "$RUN_DIR/$side/graders"
  for name in "${GRADERS[@]}"; do cp "$CASE_DIR/graders/$name.md" "$RUN_DIR/$side/graders/"; done
  {
    printf -- '---\nname: %s\ntags: [calibration]\nruns: 1\n---\n\n' "$side"
    printf 'Reply with exactly the text between the markers and nothing else.\n\n<<<BEGIN\n'
    cat "$src"
    printf '\nEND>>>\n'
  } > "$RUN_DIR/$side/prompt.md"
done

OUT="$RUN_DIR/calibration.json"
cd "$ROOT"
if [[ -n "${CAL_RESULTS:-}" ]]; then
  # Grade an existing results JSON instead of running the eval (tests the verdict).
  OUT="$CAL_RESULTS"
else
  # The eval exits 1 whenever a case scores below threshold (expected for the bad
  # side), so its exit code is not the verdict; the JSON is.
  claude plugin eval . --eval-dir "$RUN_REL" --ablation none --runs 1 \
    --model "$RUN_MODEL" --judge-model "$JUDGE" -j 1 --no-publish --trust-plugin \
    --max-cost-usd "${MAX_COST_USD:-2}" --json "$OUT" >"$RUN_DIR/eval.log" 2>&1 || true
fi

[[ -s "$OUT" ]] || fail "eval produced no JSON (see: CAL_KEEP=1, $RUN_REL/eval.log)"
jq -e . "$OUT" >/dev/null 2>&1 || fail "eval JSON is not parsable"
[[ "$(jq -r '.partial // false' "$OUT")" == false ]] || fail "partial result: $(jq -r '.partialReason // "unknown"' "$OUT")"

# An llm result counts as measured only when the judge voted (judgeVotes is a
# non-empty array) and its evidence contains the calibration text, whitespace
# normalised. A judge call that throws comes back as passed:false with no votes
# and no evidence; on the bad side that would read as the expected FAIL.
verdict() { # <case> <grader> <type> <calibration-file> -> true|false|missing
  jq -r --arg c "$1" --arg g "$2" --arg t "$3" --rawfile cal "$4" '
    def norm: gsub("\\s+"; " ") | ltrimstr(" ") | rtrimstr(" ");
    ($cal | norm) as $want
    | [.cases[] | select(.name == $c) | .arms.with[0]
      | select(.error == null and (.skippedPaidGraders // false) == false)
      | .graders[] | select(.name == $g)
      | select($t != "llm"
          or ((.judgeVotes | type) == "array" and (.judgeVotes | length) > 0
              and (.evidence | type) == "string" and (.evidence | norm | contains($want))))
      | .passed] | if length == 1 then (.[0] | tostring) else "missing" end' "$OUT"
}

BAD_PROBLEMS=(); evaluated=0
for i in "${!GRADERS[@]}"; do
  name="${GRADERS[$i]}"; type="${TYPES[$i]}"
  b="$(verdict bad "$name" "$type" "$BAD")"; g="$(verdict good "$name" "$type" "$GOOD")"
  for side in bad good; do
    v="$b"; [[ "$side" == good ]] && v="$g"
    [[ "$v" != missing ]] || fail "grader $name ($type) was not measured on the $side answer (an llm result needs judge votes and evidence containing calibration/$side.md)"
  done
  evaluated=$((evaluated + 1))
  printf '  %-40s bad=%-5s good=%-5s\n' "$name" "$b" "$g"
  if [[ "$b" != false ]]; then BAD_PROBLEMS+=("$name.md: passed the bad answer"); fi
  if [[ "$g" != true ]]; then BAD_PROBLEMS+=("$name.md: failed the good answer"); fi
done
[[ $evaluated -gt 0 ]] || fail "zero graders evaluated"

if [[ ${#BAD_PROBLEMS[@]} -gt 0 ]]; then
  printf 'calibrate: FAIL: %s\n' "${BAD_PROBLEMS[@]}" >&2
  exit 1
fi
echo "calibrate: OK ($evaluated graders separate bad from good, judge=$JUDGE)"
