# SITE-REPAIR: why `/systems/wado-ryu/` was gone, and what the other two repos need (25 December 2026)

## The cause

- `design/tokens.json` of wado-ryu has three names in two tiers: `belt-red-ink`, `belt-white` and `neutral-gray` are `primitive` in the set `dark` (the base) and `semantic` in the set `light`. They came with wado-ryu's commits `7e98d4c` and `0bfedde`.
- The rule of the toolkit (`tokens/README.md`): a name stands in one tier. `extract.py --check` refuses such a file, and `showcase.py` makes no page from it.
- The pin here is not old: the five token tools in `tools/vendor/tokens/` equal those of the toolkit's `main`, byte for byte. A newer pin repairs nothing.
- wado-ryu did not see it: its test runs `tools/tokens.mjs` (the toolkit's `check.mjs`), and that file does not know the rule. The CSS of wado-ryu is right, because CSS has no tiers.
- `tools/fetch.py` here did not ask the token tools before it replaced a good file with the refused one.

## What this repo does now

`tools/fetch.py` asks the token tools before it replaces a good token file. When they refuse the new one, the good one stays, its page links the commit it is from, and the source counts as failed. The file that is here now was refused already, so there is no good one to keep: the page comes back with the first snapshot after the change below.

## wado-ryu: `design/tokens.json`

In `sets.light`, move `belt-white`, `belt-red-ink` and `neutral-gray` from `semantic` to `primitive`, values unchanged:

```
python3 - <<'PY'
import json
path = "design/tokens.json"
doc = json.load(open(path, encoding="utf-8"))
light = doc["sets"]["light"]
for name in ("belt-white", "belt-red-ink", "neutral-gray"):
    light["primitive"][name] = light["semantic"].pop(name)
open(path, "w", encoding="utf-8").write(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
PY
npm run tokens
npm test
```

Tried in a copy at `4b7f214`: `extract.py --check` says PASS, `npm test` passes, and in `src/tokens.css` the three lines change their place in the same block; no value changes. With that file in a copy of this repo, `/systems/wado-ryu/` is built again, links the token file of `main` and has the new light colours.

## toolkit: `tokens/check.mjs`

So that a repo sees the fault in its own test. It needs a test of its own there, and a new version of the file in the repos that hold a copy.

```diff
diff --git a/tokens/check.mjs b/tokens/check.mjs
index 3f2f40d2..a04a22d8 100644
--- a/tokens/check.mjs
+++ b/tokens/check.mjs
@@ -229,7 +229,14 @@ const SAME = {
 /** One line per token, in any set, whose $value and spelling (or hex) do not say the same. */
 export function findings(doc) {
   const out = [];
+  const base = doc.sets[doc.$extensions?.[NS]?.base ?? "light"] ?? {};
   for (const [set, tree] of Object.entries(doc.sets)) {
+    const tiers = new Map(); // a name stands in one tier: extract.py --check refuses a file that has it in two
+    for (const { key, name } of [...flatten(base), ...flatten(tree)]) {
+      const first = tiers.get(name) ?? key;
+      if (first !== key) out.push(`${set}: ${name} is defined twice (${first}, ${key})`);
+      tiers.set(name, first);
+    }
     for (const { key, type, value, token } of flatten(tree)) {
       const where = `${set}: ${key}`, css = spelled(token);
       if (usesRef(value)) {
```

Tried in a copy at `a9435938`: it refuses wado-ryu's file of today with the same three names and passes the repaired one. `check.test.mjs`: 22 of 25 pass; the same 3 fail without the change too, in a copy where the toolkit's packages are not installed.
