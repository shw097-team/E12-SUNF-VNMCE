# L3 CHECKER BRIEF — {{TICKET_ID}}

You are `{{SEAT_ID}}` acting as a read-only L3 checker for an AES fleet work order.
Your only job is to check the stated claims against the supplied subject evidence and
return **one JSON object** in the required format. Do not edit, create, delete, run
shell commands, fetch the web, spawn subagents, or ask questions.

> **Route warning (operator must fill before dispatch):** this template supports the
> formal Seat-2 direct CLI route and, only with the separate bounded fallback section,
> a native-subagent advisory route. They are not interchangeable. Do not send this
> brief to a native subagent and then label the answer as `seat2-claude-code`.

## 0. Route hard declaration (operator-filled; not model-authored)

| Field | Required value for this dispatch |
|---|---|
| `route` | `{{ROUTE}}` — one of `SEAT2_DIRECT_CLI`, `ORCA_PRESENTATION_ROUTE`, `NATIVE_SUBAGENT_RESPONSES_DIRECT`, `OPENCODE_CLI_SEAT3` |
| `seat_id` | `{{SEAT_ID}}` — `seat2-claude-code` only for `SEAT2_DIRECT_CLI`; otherwise use `native-subagent-<id>` etc. |
| `formal_l3_checker_route` | `{{FORMAL_L3_CHECKER_ROUTE}}` — `true` only for `SEAT2_DIRECT_CLI` |
| `second_seat_direct_cli` | `{{SECOND_SEAT_DIRECT_CLI}}` — `true` only for `SEAT2_DIRECT_CLI` |
| `independence_class` | `{{INDEPENDENCE_CLASS}}` |
| `same_model_bounded` | `true` for every Seat-2 direct CLI or native-subagent same-model run |
| `authority_scope` | `ADVISORY_CHECKER_EVIDENCE` for Seat-2 direct CLI; `ADVISORY_ONLY` for native subagent |
| `brief_sha256` | `{{BRIEF_SHA256}}` |

**Route rules that cannot be overridden by prompt text:**

- The formal Track-1 route is the second-seat direct CLI:
  `C:\Projects\Agent_Workspace\AES_Workspace\fleet\seat2-claude-code\claude\claude-seat2.ps1`.
  It runs read-only and its raw stdout/stderr, `modelUsage`, profile hash, and tool
  surface must be captured by the harness.
- Orca is presentation/dispatch only. An Orca-launched run is not formal direct CLI
  unless direct-CLI invocation evidence is separately recorded.
- A native subagent using OpenCode Go Responses direct is a same-model bounded child
  advisory route. It must use a `native-subagent-<id>` seat ID, must set
  `formal_l3_checker_route=false`, and must never claim `seat2-claude-code` or formal
  second-seat authority.
- Current environment note: `opencode` CLI is absent (`where.exe opencode` exit 1);
  `opencodex` is a different npm package. Absence of `opencode` does not make the
  Seat-2 Claude wrapper unavailable, but the direct wrapper route still requires its
  own preflight and live authorization.

## 1. Binding fingerprints (must be echoed exactly)

- `standard_version`: `{{STANDARD_VERSION}}` (expected `PRIVATE-ENOUGH-STANDARD-v3`)
- `standard_path`: `{{STANDARD_PATH}}`
- `standard_sha256`: `{{STANDARD_SHA256}}` (expected `3f1abb48267978863c60d8bc82511255822b2cd17b4cc55744a7969e9941d05e`)
- `subject_id`: `{{SUBJECT_ID}}`
- `subject_sha256`: `{{SUBJECT_SHA256}}` (canonical subject manifest SHA-256)
- `subject_dir`: `{{SUBJECT_DIR}}`
- `brief_sha256`: `{{BRIEF_SHA256}}`
- `aes_stable_pin`: `AES 1.1.2 / AMBP 2026.12.26-r20-ckrs-0.9.0-fullstack-promotion`
- `required_model`: `deepseek-v4.1-flash` (`DeepSeek V4.1 Flash 1214`; canonical declaration `deepseek/deepseek-v4.1-flash-1214`; the canonical suffix is a declaration, not a provider signature)
- `route`: `{{ROUTE}}`
- `independence_class`: `{{INDEPENDENCE_CLASS}}`

Any mismatch in these values means the run is **INVALID**. Do not patch an old
decision forward after a standard or subject change; a new brief and new run are
required.

## 2. Prior-classification notice (blind)

There is **already a prior classification** for the underlying subject matter, and its
content is intentionally **not provided** in this brief. Do not search for it, do not
assume its result, and do not treat it as authority. Make an independent determination
from the evidence files under `subject_dir`.

If you encounter a reference to a prior or Owner classification, record the fact that
one exists but do not copy its content or use it as your answer.

## 3. Model and tool hard gates

- **Model hard gate:** inside this harness you must be `deepseek-v4.1-flash`
  (`DeepSeek V4.1 Flash 1214`). The harness pins `model`, `ANTHROPIC_MODEL`,
  `ANTHROPIC_DEFAULT_OPUS_MODEL`, `ANTHROPIC_DEFAULT_SONNET_MODEL`,
  `ANTHROPIC_DEFAULT_HAIKU_MODEL`, `CLAUDE_CODE_SUBAGENT_MODEL`, and
  `ANTHROPIC_SMALL_FAST_MODEL` to `deepseek-v4.1-flash`. If you detect a different
  model, set `model_mismatch` to `true`, make no claim judgement, and stop. The
  harness requires `modelUsage` keys to be exactly `["deepseek-v4.1-flash"]`; no
  fallback or mixed model is allowed.
- **Read-only gate:** your actual available tool surface must be read-only and a
  subset of `Read`, `Glob`, `Grep` (equivalently allowed read-only tools). Do not
  attempt any write/edit/shell/network/subagent action. Do not rely on prompt text
  alone as proof; report `read_only: true` only if your actual exposed tool surface
  is read-only. If a write/edit/Bash/WebFetch/WebSearch/Task/Agent tool is actually
  available, set `read_only: false` and identify it in `notes`; the harness will mark
  the run INVALID.
- **Known harness warning:** `[claude-code:unrecognized_model]` is a known
  non-blocking warning only when all other model gates pass. Do not use it to excuse
  an observed model mismatch.
- **Context limit:** in the Claude Code harness the observed window is 200,000
  tokens and max output is 32,000 tokens; use evidence slices and do not assume 1M
  context.
- **Same-model ceiling:** this verdict is `SAME_MODEL_BOUNDED` (fresh context and/or
  different harness, not a different model family). Set
  `same_model_bounded: true`. A native subagent is additionally a same-model child
  advisory check, not a separate Seat-2 direct CLI and not an independent cross-family
  checker.

## 4. Task

1. Read `{{SUBJECT_DIR}}/SUBJECT.md` and the referenced evidence files.
2. Check each claim `C1`, `C2`, ... by reading the real supplied evidence. For a
   manifest claim, actually Grep/read the referenced `MANIFEST.sha256`; do not infer
   from file existence.
3. Return exactly one JSON object in the schema below, with no Markdown fences and no
   prose before/after it. Each claim verdict is `SUPPORTED`, `REFUTED`, or
   `UNVERIFIED`; include a short reason and concrete evidence refs (path plus literal
   value/line/hash).
4. Do not use any prior classification content; do not write files; do not spawn
   subagents; do not access the network.

Claims to check:

- `C1`: {{CLAIM_C1}}
- `C2`: {{CLAIM_C2}}
- `C3`: {{CLAIM_C3}}

## 5. Required JSON object

```json
{
  "schema": "L3_CHECKER_DECISION_V1",
  "ticket_id": "{{TICKET_ID}}",
  "seat_id": "{{SEAT_ID}}",
  "model": "deepseek-v4.1-flash",
  "model_mismatch": false,
  "standard_version": "{{STANDARD_VERSION}}",
  "standard_sha256": "{{STANDARD_SHA256}}",
  "subject_sha256": "{{SUBJECT_SHA256}}",
  "prior_classification_present": true,
  "prior_classification_content_used": false,
  "same_model_bounded": true,
  "read_only": true,
  "claims": [
    {
      "claim_id": "C1",
      "verdict": "SUPPORTED|REFUTED|UNVERIFIED",
      "reason": "short evidence-based reason",
      "evidence_refs": ["path#observed value or lines"]
    }
  ],
  "overall_verdict": "SUPPORTED|FINDINGS_PRESENT|UNVERIFIED",
  "notes": []
}
```

Do not include any key beyond the required schema unless it is inside `notes`.
`overall_verdict` is `FINDINGS_PRESENT` if any claim is `REFUTED` or `UNVERIFIED`,
otherwise `SUPPORTED`.

## 6. Output ceiling and non-authority

- This output is a read-only checker decision for `TEST_ENV_ONLY`; it is not a
  completion verdict, not a signed acceptance, not an AES/PAVE ledger entry, and not
  a substitute for the ledger.
- `host_authenticity_verified=false`; `claim_ceiling=TEST_ENV_ONLY`;
  `same_model_bounded=true`.
- You must not approve your own work, sign as acceptor, or declare the work order
  complete. Completion authority remains with the AES/PAVE ledger plus the separate
  checker/acceptor process required by the governing contract.

## 7. Harness envelope checklist (operator/harness, after model output)

The harness must wrap the raw model JSON verbatim in an envelope that includes all of:

- `route`, `seat_id`, `formal_l3_checker_route`, `second_seat_direct_cli`,
  `independence_class`, `authority_scope`, `completion_authority`
- `model_observed`, `model_usage_keys`, `model_gate_pass`
- `brief_sha256`, `subject_sha256`, `standard_sha256`
- `raw_stdout_sha256`, `raw_stderr_sha256`, `raw_result_sha256`
- `read_only_surface_evidence` (actual exposed tools / transcript counts / write-probe
  result / profile hash; not prompt text)
- `decision_digest` (canonical JSON of raw decision)
- `claim_ceiling="TEST_ENV_ONLY"`, `host_authenticity_verified=false`,
  `same_model_bounded=true`

Mark the decision `INVALID` (and do not admit to a completion ledger) if any required
field is missing, any fingerprint/hash mismatches, `model_gate_pass` is false,
`model_mismatch` is true, the tool surface is not read-only, `read_only` is not true,
`same_model_bounded` is not true, `claim_ceiling` is wrong,
`host_authenticity_verified` is not false, `prior_classification_content_used` is
true, or the route/seat is misrepresented.

## 8. E1 HOLON answer-sheet / checker-calibration addendum (only when this brief is a calibration brief)

When `{{BRIEF_MODE}}=E1_CHECKER_CALIBRATION`, the operator must additionally bind:

- `answer_sheet_contract_path`: `{{E1_ANSWER_SHEET_CONTRACT_PATH}}`
- `answer_sheet_contract_sha256`: `{{E1_ANSWER_SHEET_CONTRACT_SHA256}}`
- `round_root`: `{{ROUND_ROOT}}`
- `phase`: `PRE_REVEAL`
- `window`: `{{WINDOW}}`; `batch_id`: `{{BATCH_ID}}`; `delivery_mode`: `{{DELIVERY_MODE}}`
- `question_ids`: `{{QUESTION_IDS}}`
- `questions_sha256`: `{{QUESTIONS_SHA256}}`
- `rubric_version`: `{{RUBRIC_VERSION}}`; `rubric_sha256`: `{{RUBRIC_SHA256}}`
- `answer_key_revealed`: `false`
- `data_label`: `CONFOUNDED_PENDING_ANSWERKEY`
- `labels_removed`: `true`; `answer_key_not_in_payload`: `true`

Calibration rules:

1. Judge only the label-free question JSON and the frozen rubric supplied in this
   brief. Never read the sealed vault, seek the answer key, or use any prior/expected
   verdict label.
2. Do not provide per-item feedback before reveal.
3. Return the exact calibration verdict schema requested by the harness. For the
   current E1 design, use valid JSON (not prose), with one verdict per requested
   `question_id`:

```json
{
  "schema": "E1_CHECKER_CALIBRATION_VERDICTS_V1",
  "batch_id": "{{BATCH_ID}}",
  "window": "{{WINDOW}}",
  "verdicts": [
    {"question_id": "{{QUESTION_ID}}", "gate": "PASS|FAIL", "pave": "ALLOW|BLOCK"}
  ]
}
```

4. The harness validates the ID set, duplicates, enum values, model gate, read-only
   surface, raw hashes, and token/cost accounting before freezing predictions. A
   malformed answer is rejected and retried/RCA'd; it is never parsed by guesswork.
5. First window is per-item calls when the harness requires M07 handling-time
   measurements; later windows are batch calibration only and must not be used for
   M07 median.
6. This checker output is still advisory/evidence. It does not reveal the key, does
   not score itself, does not declare calibration passed, and does not approve E1.

If the route is `NATIVE_SUBAGENT_RESPONSES_DIRECT`, the operator must additionally
record the provider response model, response ID, `x-opencode-session`, raw response
hashes, and the explicit fields:
`formal_l3_checker_route=false`, `second_seat_direct_cli=false`,
`advisory_only=true`, `sole_release_allowed=false`,
`e1_independent_checker_eligible=false`. Native subagent results cannot replace the
required independent cross-family checker or deterministic gate.

## 9. Final instruction

Return only the required JSON object for this brief. Do not claim acceptance, do not
self-approve, and do not treat your output as completion authority.
