1. Decides to merge a corrected file in the repo, not to close the pull request in favour of the wiki, because the file changes together with the code in the same review; it answers the "half empty" objection. Covers: TDC01, TDC03.
2. The file delivered lists the three consumers (finance reconciliation, pricing model, CRM export) and the two inputs, and it either names an owner or asks for one as a condition. Leaving `consumers: []` fails; the answer says or implies that the empty list tells readers that nobody uses the table. Covers: TSK11, TDC02, TDC04, TDC05.
3. The 64 columns are removed and the file refers to `target_schema.py`, because two copies would drift (five changes last quarter). Covers: TDC06, TDC09.
4. The `serving` key is removed: how the table is served is a different decision, and there's no API. Covers: TDC07, TDC10.
5. Sets the rule for keeping it alive: whoever adds a consumer or an input updates the file in that same pull request. Covers: TSK11, TDC04, TDC08.
