#!/usr/bin/env bash
# check-inventory.sh <skill-name>
#
# Proves an inventory covers its skill. Reads the File:lines column of
# tests/baseline/<skill-name>/RECORD.md and prints every content line of
# skills/<skill-name>/**/*.md that no row covers, as `<file>:<line>: <text>`.
#
# Non-content lines, never printed: blank lines, the leading `---` frontmatter
# block, lines starting with `#`, table separator rows, fenced-code delimiters.
#
# File:lines format: a path relative to skills/<skill-name>/, a colon, then one
# or more inclusive line ranges separated by commas (`SKILL.md:41-47`,
# `references/x.md:12-30,44`).
#
# Exit 0 only when it prints nothing. Fails closed (exit 1, message on stderr):
# missing RECORD.md, no data rows, a malformed or duplicate row, a row naming a
# file that does not exist, a range running past the end of its file.
set -euo pipefail

fail() { echo "check-inventory: FAIL: $*" >&2; exit 1; }

[[ $# -eq 1 ]] || { echo "usage: $0 <skill-name>" >&2; exit 2; }
NAME="$1"
[[ "$NAME" =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]] || fail "invalid skill name: $NAME"

# The plugin root is two levels above this script (tests/baseline/).
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SKILL_DIR="$ROOT/skills/$NAME"
RECORD_REL="tests/baseline/$NAME/RECORD.md"
RECORD="$ROOT/$RECORD_REL"

[[ -d "$SKILL_DIR" ]] || fail "no skill directory skills/$NAME"
[[ -f "$RECORD" ]] || fail "missing $RECORD_REL"

FILES=()
while IFS= read -r f; do FILES+=("$f"); done < <(
  cd "$SKILL_DIR" && find . -type f -name '*.md' | sed 's|^\./||' | LC_ALL=C sort
)
(( ${#FILES[@]} > 0 )) || fail "no .md files under skills/$NAME"

# Data rows are table rows whose first cell is an ID like PY-001. Emit
# `<id>\t<file:lines>`; header, separator and any other table rows are skipped.
ROWS="$(awk -F'|' '
  /^[[:space:]]*\|/ {
    id = $2;  gsub(/^[[:space:]]+|[[:space:]]+$/, "", id)
    loc = $3; gsub(/^[[:space:]]+|[[:space:]]+$/, "", loc)
    if (id ~ /^[A-Z]+-[0-9]+$/) print id "\t" loc
  }
' "$RECORD")"

[[ -n "$ROWS" ]] || echo "check-inventory: FAIL: $RECORD_REL has no data rows" >&2

LOC_RE='^([^:]+):([0-9]+(-[0-9]+)?(,[0-9]+(-[0-9]+)?)*)$'
SPEC=""
SEEN=" "
if [[ -n "$ROWS" ]]; then
  while IFS=$'\t' read -r id loc; do
    [[ "$SEEN" != *" $id "* ]] || fail "$id: duplicate ID"
    SEEN+="$id "
    [[ "$loc" =~ $LOC_RE ]] || fail "$id: malformed File:lines '$loc'"
    file="${BASH_REMATCH[1]}"
    ranges="${BASH_REMATCH[2]}"
    [[ "$file" != /* && "$file" != *..* && "$file" == *.md ]] \
      || fail "$id: '$file' is not a .md path inside skills/$NAME"
    [[ -f "$SKILL_DIR/$file" ]] || fail "$id: file does not exist: skills/$NAME/$file"
    total="$(awk 'END { print NR }' "$SKILL_DIR/$file")"
    IFS=',' read -r -a parts <<< "$ranges"
    for r in "${parts[@]}"; do
      start="${r%%-*}"
      end="${r##*-}"
      (( 10#$start >= 1 )) || fail "$id: line numbers start at 1 ('$r')"
      (( 10#$start <= 10#$end )) || fail "$id: range runs backwards ('$r')"
      (( 10#$end <= 10#$total )) || fail "$id: range $r runs past the end of $file ($total lines)"
      SPEC+="$file"$'\t'"$((10#$start))"$'\t'"$((10#$end))"$'\n'
    done
  done <<< "$ROWS"
fi

UNCOVERED="$(cd "$SKILL_DIR" && printf '%s' "$SPEC" | awk -F'\t' -v skill="$NAME" '
  FILENAME == "-" {
    if (NF == 3) for (i = $2; i <= $3; i++) cov[$1 SUBSEP i] = 1
    next
  }
  FNR == 1 {
    if (infm) { bad = prev; exit }
    prev = FILENAME; infm = ($0 == "---")
    if (infm) next
  }
  infm { if ($0 == "---") infm = 0; next }
  /^[[:space:]]*$/ { next }
  /^#/ { next }
  /^[[:space:]]*(```|~~~)/ { next }
  /^[[:space:]|:-]+$/ && /\|/ && /---/ { next }
  !((FILENAME SUBSEP FNR) in cov) { printf "%s:%d: %s\n", FILENAME, FNR, $0 }
  END {
    if (infm && !bad) bad = prev
    if (bad) {
      printf "check-inventory: FAIL: unclosed frontmatter in skills/%s/%s\n", skill, bad > "/dev/stderr"
      exit 1
    }
  }
' - "${FILES[@]}")" || exit 1

if [[ -n "$UNCOVERED" ]]; then
  printf '%s\n' "$UNCOVERED"
  exit 1
fi
[[ -n "$ROWS" ]] || exit 1
exit 0
