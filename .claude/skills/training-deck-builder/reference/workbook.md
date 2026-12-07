# workbook: make the participant workbook

The workbook-generator is an AIRE organisation skill (`workbook-generator:workbook-generator`). Call it; never edit it.

## Steps

1. **Find the pair.** `<deck>.pptx` and `<deck>.copyables.json` sit side by side, both written by the build. If either is missing, build the deck first (the build command in SKILL.md).
2. **Run the workbook-generator** with the Skill tool on that .pptx. Tell it to pass `--copyables <deck>.copyables.json` to `wb_kit.py draft`, `lint` and `build`, and to `check_pack.py`. Without that file the workbook has no full prompts: slides show excerpts and the generator never reads speaker notes.
3. **Clean the draft.** Delete any `p-sNN` prompt block it lifted from a slide excerpt. The copyable with the full text is already in the draft.
4. **Lint** and report the result. A failing lint is reported with its lines, not hidden.

## Report

Where the workbook pack is, the lint result, and any prompt the draft is missing.
