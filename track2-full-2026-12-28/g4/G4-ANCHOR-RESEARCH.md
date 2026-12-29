# G4 四機制外部錨點研究摘要（軌二 v2，T11）

- 生成時間：`2026-12-29T00:01:08.338+08:00`（UTC `2026-12-28T16:01:08Z`）
- **Claim ceiling**：`TEST_ENV_ONLY`
- **dual_promotion_allowed**：`false`
- **Owner acceptance**：`PENDING_OWNER`；非施工、非正式資格、非發布、非升格
- 唯讀來源：第一程 `track2-e12-decode-2026-12-28/g4`、`source/`、GEN1 `evidence/gate-real/`、相關研究包；僅寫 `g4/G4-ANCHOR-RESEARCH.json` 與本檔

## 0. 先講結論

| 機制 | Disposition | 主要候選（等級） | 核心限制／缺口 |
|---|---|---|---|
| `delegation_decay` | `STRONG_ANCHOR_CANDIDATE` | NDSS 2014 Macaroons（T1，衰減核心，2014 窗外）；WIMSE draft-04（in-window 但 individual draft，非正式標準） | Macaroons 只覆蓋 context-restricted delegation；WIMSE §9.4 明言 sibling composition 需外部 shared accounting；RFC 8693 的 nested `act` 只是 audit |
| `permit_interception` | `STRONG_ANCHOR_CANDIDATE` | OpenAI 官方 Guardrails/Approvals 文件（T2，current）；NIST SP 800-207（T2，2020 background） | 邊界攔截與 fail-closed 原則有官方文件；但官方頁自警 guardrails 不是無處不在，arXiv 2611.40820/2611.19237（preprint）顯示 hook/approval 有不完整 |
| `effect_reconciliation` | `STRONG_ANCHOR_CANDIDATE` | AWS Builders' Library「Making retries safe with idempotent APIs」（T2，頁面更新 2026-12-16） | 明確支持無回應→先 reconciliation、unique client ID、idempotency、payload mismatch、ACID；但依賴 provider idempotency/ACID，且 AWS 自承仍有不明 |
| `evolution_eligibility` | `STRONG_ANCHOR_CANDIDATE` | MDPI *Digital* 2026, 6(4), 95（T1 peer-reviewed，published 2026-11-30，DOI 10.3390/digital6040095） | 直接支持 lifecycle gates、promotion precision、accountable owner 非 model/scheduler、independent review、revocation；未直接證明 E12 三層任務/能力/發布分離，且為單作者研究 |

**注意**：`STRONG_ANCHOR_CANDIDATE` 只代表有合格的 T1/T2「候選」可供審查，不代表機制已證明、不代表 E12 已實作、不代表可升格；`dual_promotion_allowed=false` 不變。若嚴格套用原始 G4 的 2026-11-01 後配對窗，`delegation_decay` 的主候選 Macaroons（2014）窗外，僅非正式 WIMSE draft 在窗內，將回落 `NO_EXTERNAL_ANCHOR`；其他機制亦已在 JSON 的 `strict_original_g4_window_view` 標明。

## 1. 方法與網路如實紀錄

- Shell 端 HTTPS 嘗試抓 arXiv/NIST 被 sandbox 拒絕（socket access denied）；因此沒有用 shell 假稱 live fetch。
- 可及的公開主要頁面改以 CUA in-app browser 唯讀打開，未登入、未發布、未花費、未碰憑證；已核對頁面文字。
- 唯讀檢查範圍：第一程 `g4/`（5 檔）、`source/`（source pin 66 檔）、GEN1 `evidence/gate-real/`（含 g4 receipts/preregistration/sets/calibration）、相關研究包與本機 web ledger。
- 第一程 11 個 raw bytes 重新 SHA-256：**11/11 相符**。第一程 `G4-DISPOSITION.json` 未修改；其原判 4/4 `NO_EXTERNAL_ANCHOR` 保留為歷史基線。

## 2. 強錨點標準與排除規則

- 接受：T1 peer-reviewed / independent measurement；T2 official documentation（政府／標準／官方工程文件；非績效自述）。
- 不接受為強錨點：T3 廠商自述/blog、T4 社群 repo/post、非同儕審查 arXiv 作唯一支持、非正式 individual Internet-Draft、哲學宗教（工程權重 0）。
- 每個候選記錄：source type、title、authors/org、year、stable locator/URL/DOI/local file+line、quote/digest、主張對位、反證檢查、是否達強錨點標準、可否採信與限制。JSON 附 SHA-256 file/quote hashes。

## 3. 四機制候選與反證摘要


### 委派衰減（delegation_decay） — `STRONG_ANCHOR_CANDIDATE`

**機制主張**：子胞腔權限不得超過母胞腔授權與作用域交集；母 Holon 能力不得自動完整複製；多 Cell 組合不得間接取得原不具備的授權；委派鏈需衰減且防循環。

| 候選 | Source type / grade | 主張對位 | 反證／限制 |
|---|---|---|---|
| DELEG-MACAROONS-NDSS-2014: Macaroons: Cookies with Contextual Caveats for Decentralized Authorization in the Cloud | peer_reviewed_conference_paper / T1 | PARTIAL_CORE_ATTENUATION: supports contextual confinement of delegated authority; does not itself define principal-bound multi-hop agent chains, bounded depth/cycles, or a no-combination theorem. | Out of original G4 2026-11-01..2026-12-28 window (2014 paper). |
| DELEG-WIMSE-DRAFT-04: Verifiable Attenuated Delegation for AI Agent Chains (draft-asor-wimse-agent-delegation-chain-04) | ietf_individual_internet_draft_in_progress / DRAFT | STRONG_TECHNICAL_ALIGNMENT for hopwise subset, principal invariance, depth bound and not combining chains; not an official final standard and does not implement Holarchy itself. | Status disclaimer: individual Internet-Draft, not endorsed by IETF and no formal standing. |
| DELEG-RFC8693-COUNTER: RFC 8693: OAuth 2.0 Token Exchange | ietf_rfc_official_standard / T2 | COUNTEREVIDENCE/INSUFFICIENT: official OAuth token exchange records prior actors for audit, but does not enforce chained attenuation across depth >=2 by itself. | Direct text contradicts using nested OAuth act claim alone as proof of enforced multi-hop attenuation. |
| DELEG-UCAN-SPEC-LOCAL: UCAN spec v1.0.0 (local digest only) | open_protocol_specification_local_secondary / T4_OR_OPEN_SPEC_LOCAL_SECONDARY | LOCAL_DIGEST_ATTENUATION: per-hop restate or diminish; revocation monotone; expiry priority. Relevant but only secondary local digest. | Not primary-fetched; open spec repo is not peer-reviewed or official standards documentation; local report treats as shape-only borrowing with DID mismatch. |
| DELEG-BISCUIT-SPEC-LOCAL: Biscuit Authorization Token Specification v3.3 / biscuit-python / leastward local digests | protocol_specification_and_vendor_package_local_secondary / T3_T4_LOCAL_SECONDARY | PARTIAL_LOCAL_ONLY: offline attenuation and authorizer final allow/deny. | Local laneC records bearer-credential, log-leak-of-child-minting-key, weak offline revocation, pre-1.0 API, Datalog-injection failure modes. |
| DELEG-ARXIV-COMPOSITION-PREPRINT: Cross-Carrier Composition Attacks: A Novel Attack Surface in Pluggable LLM Agent Harnesses | arxiv_preprint_not_peer_reviewed / PREPRINT | COUNTEREVIDENCE/CONTEXT: component-level approvals do not prevent composition boundary violations; supports joint policy/red-team requirement rather than an attenuation anchor. | Preprint, author-run red-team benchmark, three carrier types only, no complete defense or peer review. |
| DELEG-ARXIV-MEMORY-PERMISSION-PREPRINT: Memory Is Not Permission: Guarding Tool Calls Driven by Agent Long-term Memory | arxiv_preprint_not_peer_reviewed / PREPRINT | COUNTERCONTEXT: derived memory can amplify authority; supports keeping authority separate from information; does not anchor Holarchy attenuation formula or cycle prevention. | Preprint, not peer-reviewed; authors own benchmark; 0.84% average UTCS nonzero; limited attacks. |

**Gaps**：
- Macaroons NDSS 2014 is T1 but only partial core (attenuation/context confinement), old/out-of-window, and does not address Holarchy cycles or no-composition theorem.
- WIMSE draft-04 is in-window and directly aligned but is an individual non-endorsed Internet-Draft (not final T2); it itself concedes sibling composition can exceed aggregate limits absent external accounting.
- RFC 8693 nested act claim is audit-informational only; UCAN/Biscuit/AAT are secondary/non-peer-reviewed; 2612.41397 and 2612.40629 are preprints.
- No peer-reviewed/official source found that locks the exact E12 subset-intersection formula + cycle prevention + cross-cell no-composition in one final standard.

**嚴格原始 G4 窗檢視**：If original G4 2026-11-01..2026-12-28 window is mandatory for strong support, Macaroons (2014) is out; only non-final WIMSE draft is in-window -> fallback NO_EXTERNAL_ANCHOR.

**第一程 frozen g4 基線**：`external_anchor_status=NO_EXTERNAL_ANCHOR`、`triage=NO_ANCHOR_WEAK_SUPPORT_DOWNGRADED_ONE_STEP`、`strong_anchor_count=0`。
- 弱支持（不升格）：`T3` https://harborgovcon.com/blog/what-a-governed-agent-fleet-costs — supports fleet failure surface; single workload, not benchmark
- 反證／限制（保留）：`T3` https://harborgovcon.com/blog/what-a-governed-agent-fleet-costs — first-party single workload/model/week; cannot imply LAFE guarantee


### Permit 攔截（permit_interception） — `STRONG_ANCHOR_CANDIDATE`

**機制主張**：沒有合法 ExecutionGrant 不得執行受管制效果；Grant 失效、Scope 不合或資源不足即拒絕；工具邊界需自行驗證權限，不能依賴上游 Agent 已通過評估。

| 候選 | Source type / grade | 主張對位 | 反證／限制 |
|---|---|---|---|
| PERMIT-OPENAI-GUARDRAILS-DOCS: Guardrails and human review \| OpenAI API（OpenAI 官方頁） | official_vendor_engineering_documentation / T2 | STRONG_CORE_DESIGN_ALIGNMENT: tool boundary must validate/approve before side effects, enforce permissions server-side, bind approval to arguments, and fail closed on review timeout/unavailability. | Same page warns agent-level guardrails do not run everywhere and framework applications do not automatically inherit Codex Auto-review; implementation coverage not guaranteed. |
| PERMIT-NIST-SP800-207: NIST SP 800-207: Zero Trust Architecture | government_official_technical_publication / T2 | PARTIAL_BACKGROUND: no implicit trust and authorization before resource access generally support fail-closed boundary control; NIST is session/resource oriented and does not define E12 ExecutionGrant or per-tool effect checks. | Out of original G4 window (2020). |
| PERMIT-ARXIV-AUDITABLE-AUTH-PREPRINT: Auditable Authorization for LLM Agents: Empirical Evidence Across Model, Harness, and Workflow Layers | arxiv_preprint_not_peer_reviewed / PREPRINT | COUNTERCONTEXT: approval/rejection must be enforced at protected-effect boundary; empirical findings show approval implementations leak or stall. Not a strong anchor (preprint, authors own study). | Preprint, not peer-reviewed; limited models/workflows; no independent replication. |
| PERMIT-ARXIV-INTERCEPTION-POINTS-PREPRINT: One Policy, Four Interception Points: Differential Testing of Agent Governance | arxiv_preprint_not_peer_reviewed / PREPRINT | COUNTERCONTEXT: hook interception is incomplete and can skip PDP; supports multi-point differential testing/coverage gates rather than a strong anchor. | One system/one laptop, preprint; adapter config affects results; not peer-reviewed. |
| PERMIT-ARXIV-MEMORY-PERMISSION-PREPRINT: Memory Is Not Permission: Guarding Tool Calls Driven by Agent Long-term Memory | arxiv_preprint_not_peer_reviewed / PREPRINT | COUNTERCONTEXT: memory-derived arguments can amplify authority; supports argument-level authorization receipts. Preprint only. | Not peer-reviewed; self-run benchmark; residual 0.84% UTCS; limited attack panel. |
| PERMIT-ARXIV-COMPOSITION-PREPRINT: Cross-Carrier Composition Attacks: A Novel Attack Surface in Pluggable LLM Agent Harnesses | arxiv_preprint_not_peer_reviewed / PREPRINT | COUNTERCONTEXT: component-level review does not prevent cross-component boundary violation; supports joint gate/red-team. | Preprint; author-run red team; no full defense. |

**Gaps**：
- T2 official docs support boundary permission/approval/fail-closed design, but do not prove all E12 execution paths are covered or that E12 ExecutionGrant/scope/fence implementation is correct.
- OpenAI docs explicitly warn agent-level guardrails do not run everywhere and framework apps must add enforcement; NIST SP 800-207 is 2020 session-oriented background.
- Strongest empirical completeness failures (2611.40820, 2611.19237) are preprints, not peer-reviewed/independent measurements.

**嚴格原始 G4 窗檢視**：If undated official pages are not treated as in-window, NIST (2020) is out and OpenAI page is undated -> fallback NO_EXTERNAL_ANCHOR under strict dated-window rule.

**第一程 frozen g4 基線**：`external_anchor_status=NO_EXTERNAL_ANCHOR`、`triage=NO_ANCHOR_WEAK_SUPPORT_DOWNGRADED_ONE_STEP`、`strong_anchor_count=0`。
- 弱支持（不升格）：`T4` https://techdev.fun/tools/agent-seatbelt — OPA/Rego + signed checkpoints; phase 1, not sandbox
- 弱支持（不升格）：`T4` https://github.com/NVIDIA/Nomos — single-use Writ + hash-linked ledger; experimental
- 反證／限制（保留）：`T3` https://bizflowai.io/blog/deepseek-v41-flash-1214-mit-weights-desktop-control — official docs note lock screen/UAC can block unattended Windows runs


### 效果對帳（effect_reconciliation） — `STRONG_ANCHOR_CANDIDATE`

**機制主張**：不明效果進入 UNKNOWN_EFFECT 先對帳、停止重試；不得假定失敗而自動重做；需 idempotency key、receipt/readback，只有確認 NOT_APPLIED 才可進行有界重試。

| 候選 | Source type / grade | 主張對位 | 反證／限制 |
|---|---|---|---|
| EFFECT-AWS-IDEMPOTENT-RETRIES-DOCS: Making retries safe with idempotent APIs (Amazon Builders' Library) | official_vendor_engineering_documentation / T2 | STRONG_CORE_DESIGN_ALIGNMENT: no-response ambiguity requires reconciliation before retry; stable caller request ID + idempotency + payload binding/quarantine + atomic recording. | Article states reconciliation may still be uncertain if resource was created by another provisioning process; idempotency requires service-side atomic support. |
| EFFECT-ARXIV-OPCP-PREPRINT: Keep the Process, Change the Supplier: Runtime Governance for Tool-Using AI Agents | arxiv_preprint_not_peer_reviewed / PREPRINT | STRONG_CORE_CONTEXT: recorded uncertain outcomes, stop blind retry, persistent state; directly aligned but preprint with synthetic suppliers and no LLM. | Preprint, not peer-reviewed; scripted requests/synthetic suppliers; no language model or autonomous agent evaluated. |
| EFFECT-TEMPORAL-DOCS-LOCAL-LEAD: Temporal durable execution / retry policy official docs (local secondary digest only) | official_documentation_local_secondary_lead / T2_CLAIMED_LOCAL_SECONDARY | PARTIAL_LOCAL_DIGEST: durable history/replay/retry; external effect already executed but unrecorded still needs idempotency/readback. | Primary page not fetched; local table itself notes external effect already executed without record remains a risk; no direct E12 proof. |

**Gaps**：
- AWS T2 doc anchors no-response ambiguity -> reconciliation, stable client ID, idempotency, mismatch validation, atomicity; it does not anchor E12 independent acceptance/readback or every grant/fence clause.
- Idempotent reconciliation depends on provider support and ACID storage; AWS itself notes residual ambiguity and complexity cost.
- 2611.26966 is a preprint with synthetic suppliers and no LLM; prior VNX/agent-seatbelt/Perslis supports are T4/out-of-window and VNX hash chain is off by default.

**嚴格原始 G4 窗檢視**：AWS page has update metadata 2026-12-16; if original publish date must be in-window and update does not count, fallback NO_EXTERNAL_ANCHOR; 2611.26966 is preprint.

**第一程 frozen g4 基線**：`external_anchor_status=NO_EXTERNAL_ANCHOR`、`triage=NO_ANCHOR_WEAK_SUPPORT_DOWNGRADED_ONE_STEP`、`strong_anchor_count=0`。
- 弱支持（不升格）：`T4` https://github.com/Vinix24/vnx-orchestration — receipts + audit trail; hash chain off by default, not tamper-evident
- 弱支持（不升格）：`T4` https://research.perslis.com/assets/provenance-first-extraction-v2.pdf — provenance-first extraction; Sep 14 outside window, author self-report
- 反證／限制（保留）：`T4` https://github.com/Vinix24/vnx-orchestration — hash chain default off; not tamper-proof
- 反證／限制（保留）：`T1` https://arxiv.org/html/2612.14093v1 — memory paper is PostgreSQL, no FTS5/tool permission; not support for memory-as-permission


### 演化資格（evolution_eligibility） — `STRONG_ANCHOR_CANDIDATE`

**機制主張**：研究候選不得自我升格；須經獨立驗收才可進入正式能力；任務資格、能力資格與發布資格分離；單次偶然成功不得等於通用能力合格。

| 候選 | Source type / grade | 主張對位 | 反證／限制 |
|---|---|---|---|
| EVOL-MDPI-DIGITAL-6040095: Strategic Verification for Long-Running LLM Agents | peer_reviewed_journal_article / T1 | STRONG_CORE_DESIGN_ALIGNMENT: lifecycle/verification gates before persistent capability promotion, multi-dimensional reliability, accountable institutional owner not model/scheduler, independent security review and revocation before broad reuse. | Single-author study; simulation plus one campus-information runtime agent (77 tasks, 2310 episodes); not independent replication. |
| EVOL-NATURE-MI-CASCADE-MISALIGNED: Cumulative agentic skill creation through autonomous development and evolution (CASCADE) | peer_reviewed_journal_article_local_secondary / T1_CLAIMED_LOCAL_SECONDARY | MISALIGNED: reports autonomous skill creation/reuse and self-reflection; does not establish a no-self-promotion rule, independent acceptance, or task/capability/release qualification separation. | Primary not fetched; local digest only; shows autonomous evolution capability, not governance eligibility; cannot be used as strong support for this mechanism. |
| EVOL-ARXIV-FEEDBACK-FREE-PREPRINT: How Feedback-Free Self-Evolution Reshapes Agent Skills: A Systematic Study | arxiv_preprint_not_peer_reviewed / PREPRINT | COUNTERCONTEXT/SUPPORT_PARTIAL: without task/run/judgment feedback self-evolution degrades skills; supports independent evaluation gate but preprint only. | Preprint, not peer-reviewed; experimental benchmark scope only; no governance implementation. |
| EVOL-ARXIV-PROCESS-ADHERENCE-PREPRINT: Coding Agents (Don't) Adhere to Process Requirements | arxiv_preprint_not_peer_reviewed / PREPRINT | COUNTERCONTEXT: passing code tests does not equal process compliance; supports separate process/acceptance evidence from implementation success. Preprint only. | Preprint, authors own mutation study (100 tasks, four models); not peer-reviewed. |

**Gaps**：
- MDPI Digital 2026 is peer-reviewed/in-window and directly supports lifecycle gates, promotion precision, accountable institutional owner, independent review and revocation.
- It does not directly prove E12 three-tier task/capability/release separation or an E12 independent checker; study is single-author, simulation + one runtime agent, with non-significant medium-budget result.
- Nature MI CASCADE is peer-reviewed but misaligned (autonomous skill acquisition, not promotion governance); 2611.25534 and 2612.12229 are preprints.

**嚴格原始 G4 窗檢視**：MDPI Digital published 2026-11-30, peer-reviewed and in-window -> remains STRONG_ANCHOR_CANDIDATE under strict window rule.

**第一程 frozen g4 基線**：`external_anchor_status=NO_EXTERNAL_ANCHOR`、`triage=NO_ANCHOR_DOWNGRADED_ONE_STEP`、`strong_anchor_count=0`。

## 4. 主要候選原文摘錄（摘要）

- **Macaroons (NDSS 2014)**："...macaroons can flexibly confine how, by whom, and in what context, authority can be exercised."
- **WIMSE draft-04 §1**："The security requirement is a single invariant: the authority exercised at any hop MUST be a subset of the authority granted at the hop that delegated to it..."；但同一草案 §9.4："Individually permitted delegations compose into an outcome nobody permitted."
- **OpenAI 官方文件**："...don’t rely only on agent-level input or output guardrails. Put validation next to the tool that creates the side effect."；"...fail closed if review times out or becomes unavailable."
- **NIST SP 800-207**："Zero trust assumes there is no implicit trust granted to assets or user accounts..."；"Authentication and authorization ... are discrete functions performed before a session ... is established."
- **AWS Builders' Library**："...the provisioning process has to perform a reconciliation to determine whether this workload is running or not."；同頁要求 unique caller-provided client request identifier、parameter mismatch validation、ACID。
- **MDPI Digital 2026**："Deployment decisions should be made by accountable institutional owners rather than the model or scheduler."；"Capability promotion should account for both task benefit and misuse potential, with restricted tools, rate limits, sandboxing, and revocation mechanisms applied before broad reuse."

## 5. 反證與不要過度宣稱

- `arXiv:2612.41397`（preprint）：component-level security review can be bypassed by cross-carrier composition; 50.8% held-out attack success in authors' run — countercheck; not a strong anchor
- `arXiv:2612.40629`（preprint）：derived memory can amplify authority; memory content must be separated from executable authority — countercheck; not a strong anchor
- `arXiv:2611.40820`（preprint）：hook interception covers 77% of drivable cases at one system; >=2^53 integer skips PDP — countercheck; not a strong anchor
- `arXiv:2611.19237`（preprint）：approval completeness failures: 7/300 unfinished despite zero denied effects; 4/59 n8n workflows execute after Reject — countercheck; not a strong anchor
- `WIMSE draft-04 §9.4`（individual internet-draft）：pairwise attenuation does not bound aggregate sibling spend; external shared accounting/allocation required — countercheck and technical nuance
- `RFC 8693 §4.1`（official RFC）：nested act claims are informational only and not used in access control — limits using token exchange as an attenuation anchor
- `VNX README (first-pass T4)`（community repo）：hash chain off by default; ledger not tamper-proof; review gates advisory — weak/not strong; prior G4 recorded
- `agent-seatbelt page (first-pass T4)`（community tool page）：phase 1, no benchmark, not a sandbox — weak/not strong; prior G4 recorded
- `Perslis provenance PDF (first-pass)`（out-of-window author self-report）：signed receipts/independent verifier shape; acquisition/signing not public — weak/out-of-window; prior G4 recorded

## 6. 證據與輸出

- 本摘要 JSON：`C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25\track2-full-2026-12-28\g4\G4-ANCHOR-RESEARCH.json`
- 本摘要 MD：`C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25\track2-full-2026-12-28\g4\G4-ANCHOR-RESEARCH.md`
- 第一程 frozen g4 raw hash 重核：**11/11**
- 已 hash 的本地唯讀檔案數：**30**；quote hashes 見 JSON `evidence_hashes.quotes`。
- 所有 canonical URL/DOI、quote、local file+line 與 SHA-256 詳見 JSON。

## 7. 停點

- 研究交付完畢；只寫指定兩檔；不改其他檔、不施工、不升格、不發布、不花費。
- `claim_ceiling=TEST_ENV_ONLY`；`dual_promotion_allowed=false`；後續是否採信須獨立審查人覆核。
