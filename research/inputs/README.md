# Research inputs and emitted CLI artifacts

`research-brief-v3.json` is the ResearchBrief emitted by the CKRS `brief` command at the run root during startup. It is byte-identical to [`../brief.json`](../brief.json) (11,616 bytes; SHA-256 `d41d0d67ff5020737c63f1745a4d99af0785d46288c6ff9f63a62f7de5c1f837`).

`evidence/ckrs-brief.stdout.json` records the original command-level `brief_ref: research-brief-v3`. During v3 closeout hygiene the duplicate root file was moved here as `research-brief-v3.json` so the run root contains only current control/closeout documents while the CLI trace remains resolvable.

Lifecycle: `SUPPORTING_INPUT_DUPLICATE_RELOCATED` (not a second canonical brief; canonical analysis input is `research/brief.json`).
