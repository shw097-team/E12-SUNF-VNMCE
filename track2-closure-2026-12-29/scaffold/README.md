# E12 Track2 Closure Scaffold (v3.0.0 / GATE 3.1.0)

Temporary, local test-environment scaffold for the 2026-12-29 Track2 closure session.
It is **not** a second runtime, registry, product qualification, or release artifact.

## Version and claim boundary

- `scaffold_version`: `E12-TRACK2-SCAFFOLD/3.0.0`
- `gate_version`: `E12-TRACK2-SEMANTIC-GATE/3.1.0`
- `claim_ceiling`: `TEST_ENV_ONLY`; supply/S3 declared ceiling `DESIGN_ONLY`
- `owner_acceptance`: `PENDING_OWNER`; `authority_granted=false`; `release_eligible=false`
- `dual_promotion_allowed=false`; no AMBP assembly, no SUNF initial implementation, no ACC-2/Gen2

## CLI entrypoint

Run from the session root with `python -B`:

```text
python -B scaffold/cli.py version
python -B scaffold/cli.py decode-span --source-file <pinned source> --start-line N [--end-line N]
python -B scaffold/cli.py verify-item --item <item.json>
python -B scaffold/cli.py verify-supply --manifest supply-v3/SUPPLY-MANIFEST.json
python -B scaffold/cli.py verify-ledger
python -B scaffold/cli.py verify-value-field
```

The supply verifier checks all item/gate hashes, quote spans against pinned read-only
sources, the receipt hash chain, triple-overlap evidence, and Track3 v1.1 bridge
fields (`concept_alignment.concept_ids` + `subject_digest`, loser-term ban).

## Modules

- `semantic_gate.py` — semantic GATE 3.1: core semantic criteria, three overlap axes
  (book self-consistency, E12 cross-book, SUNF-HMGF v1.1 reference), and the
  `+1` experiment check. The `+1` acceptor is explicitly a local deterministic rule
  acceptor (`external_independent=false`, `completion_authority=false`), not an
  external or Owner acceptance.
- `semantic_decoder.py` — v3.0.0 quote-faithful minimal decoder. Every decoded rule
  contains at least two exact quote fragments; invariant and boundary each contain
  at least one. It does not add mechanism-specific obligations beyond the quote.
- `decode_pipeline.py` — builds v3 supply items with clause alignment, consumer pin,
  value-field guard, Track3 v1.1 `concept_alignment`, KAF external reference fields,
  loser-oracle reference, and baseline-delta trigger reference.
- `track3_bridge.py` — read-only verifier for Track3 baseline-v1.1 (Owner accepted
  2026-12-29): 306 adopted concepts, 21 resolved conflicts, 172,411 provenance-only
  concepts forbidden as specification; also verifies `subject_digest` and loser terms.
- `overlap_axes.py` — clause index and three overlap axes. The SUNF-HMGF axis requires
  Track3 baseline-v1.1 reference evidence.
- `profile_policy_kernel.py`, `governance_kernels.py`, `span_semantics.py` — local
  policy/contract kernels used by GATE and acceptance probes (rights isolation,
  authority separation, promotion separation, append-only lineage, holon federation,
  exact quote span verification).
- `receipt_ledger.py` — append-only hash-chain receipt ledger.
- `fabric_adapter.py` — Track1 shadow envelope binding helper; Track2 does not run
  shadow measurement and does not adjudicate false blocks.
- `corpus_selector_v3.py` — deterministic corpus selector for v3 candidates.
- `CONSUMER-REGISTRY.json` — temporary local scaffold consumer registry; explicitly
  not a second runtime or production registry.

## Tests and machine checks

Unit tests live in `../harness/tests/`. The closure acceptance run and GATE replay
use `harness/run_track2_acceptance_v3.py`, `harness/run_e2e_replay_v3.py`, and the
seal restore rerun recorded under `../seal/RESTORE-RERUN.json`.

## Boundary

This scaffold is removable local test scaffolding. It does not grant authority,
promote candidates, qualify any capability, or authorize assembly, SUNF initial
implementation, ACC-2/Gen2, dual promotion, publication, spend, or credential access.
