# LANE-G_WEB — GENIE-FINAL 外部查證（唯讀）

> 生成日：2026-12-28（研究包日期，Asia/Taipei）｜角色：Lane G 外部查證子代理
> 邊界：唯讀原研究包；未讀取或輸出任何 API key；未施工；只寫本檔與 `web/WEB-LEDGER.json`。
> 查驗對象：39／40 的 11 個外部 URL、Main 已存三個 ledger、arXiv `arxiv_focused` 11 篇、官方頁與 GitHub releases 現況，以及與 PAVE／IOEL／CAME／SPFR／LAFE 的交叉比對。
> 結論口徑：**外部同向 ≠ 本系統已證明；無資料 ≠ 不存在；舊文 ≠ 窗內新文**。本案五件家族維持「已證明 0」的宣稱上限。

---

## 0. 摘要與硬結論

1. **39 號檔內 0 個 http(s) URL；11 個 URL 全部在 40 號檔。** 11/11 URL 直抓 HTTP 200，對應 11 個 raw 檔（10 HTML + 1 PDF）均存在且 SHA-256 與 `citations-probe.json` 相符。PDF 由本 Lane 另行抽取，25 頁、81,049 字元（pypdf；有 fontTools 警告但未阻斷抽取）。
2. **Main 三個 ledger 的 HTTP 與來源母數**：搜尋／官方 ledger 共 72 次請求（58×200、10×202、3×403、1×404），加 `citations-probe.json` 的 11×200，合計 83 次（69×200、10×202、3×403、1×404）；解析到 289 條結果／release 記錄；三個 ledger＋引用合計 **283 個不同 URL**。202／403 是限流或封鎖，**不是 0 結果**。
3. **日期不是全部落在窗內**：`provenance-first-extraction-v2.pdf` 標頭與建立日期是 **2026-09（9/14）**，`omega.build` 文章是 **2026-04-27 發表、2026-05-20 更新**；`buildwithaitoday` walking skeleton **無發布日**（概念源於 1999／2004，頁面僅提到 2026 模板）。三者不能當成 2026-11-01 後的新證據。VNX／agent-seatbelt／Nomos 的 GitHub 或工具頁本身未顯示發布日；只能確認查驗當日內容與各自最新 release／repo 狀態。
4. **VNX 的關鍵遺漏**：40 說 VNX 有「確定性閘門＋每派工收據＋第二模型審查」屬實；但 VNX 自己寫明 **「The hash chain exists but is off by default per project, so the ledger is a trail you can read back, not a tamper-proof record.」**。若把 VNX 當成 tamper-evident 帳本背書，是選擇性引用。VNX 也自認不是完整安全邊界、不證明正確性、預設不是 hands-off。
5. **最強反證集中在「記憶不是權限」與「跨載體組合攻擊」**：`2612.40629` 直接指出系統混淆「記憶的資訊用途」與「工具參數的執行權威」，並提出 authorization amplification；`2612.41397` 顯示兩個各自通過安檢的元件（不同 carrier）組合起來可在 50.8% held-out runs 成功攻擊。這直接打到 CAME 記憶、PAVE 政策面與 LAFE checker 的「元件級放行即安全」假設。
6. **Windows 無人值守與 UAC 的官方事實支持 40 自己的風險欄，不支持「全鏈零 UAC 已成立」**：DeepSeek 官方 Computer Use 文件明寫 Windows 11 x64、WSL 不支援、**locked screen 或 UAC prompt 會阻擋 agent**；Microsoft UAC 說 elevation prompt 在 secure desktop、需使用者同意／憑證；Task Scheduler 的 S4U 不存取網路或加密檔、Password 需註冊時供密碼、InteractiveToken 需已登入；Codex Windows sandbox 的 MXC 需 Windows 11 特定 builds，legacy elevated 設定需要管理員核准且 UAC 被拒會失敗；Claude Code Bash sandbox 預設關閉且官方直言 **不是安全邊界**、hooks 與本地 MCP 在 sandbox 外執行。
7. **`30–37%` 與 `≥20%` 的數字不在被引用的 arXiv 2612.14093，也不在三個 ledger 中**。14093 的實際數字是：78 個 LongMemEval knowledge-update 中 relation signals 97.44% accuracy；hard chunk filtering 使 historical/comparative 從 100.0% 掉到 28.6%（McNemar p=0.0020）；naive retraction 汙染 63.9% hubs、relations 少 91.0%；且論文自承 entity-vertex belief-time 仍泄漏 32.5%（52/160）。40 的「30–37%／≥20%」必須刪除或另補來源，不能掛在 14093 名下。
8. **外部同向證據只支持「形狀」**：Harbor 408 depth-one 實錄、VNX、agent-seatbelt、Nomos、TAP 式 formal verification、ACaC 式 declarative control、memory permission、OpenCode Go 的 DeepSeek V4.1 Flash 1214 路由，皆只說明方向可行或邊界存在；本案 PAVE／IOEL／CAME／SPFR／LAFE **0/5 已證明**不變，40 的「外界無整包同形產品」是未經全市場掃描的否定存在宣稱，應降為 UNVERIFIED。

---

## 1. 方法與失敗紀錄表

### 1.1 三個 ledger 審計

| 區塊 | 擷取時間 | 請求數與 HTTP | 結果／項目 | 主要失敗或不可用 |
|---|---:|---:|---:|---|
| `citations-probe.json` | 2026-12-28T14:39:21+0800 | 11；11×200 | 11 列；10 HTML + 1 PDF；raw 11 檔 | 無 HTTP 失敗；`contentintech` raw 恰為 524,288 bytes，疑似達擷取上限而截斷（關鍵段仍可讀）；PDF 無 text 欄位，本 Lane 另行抽取 |
| `search-round1-ledger.json` | 2026-12-28T06:40:54.509538+00:00（=14:40:54 +0800） | 48；43×200、3×403、2×202 | GitHub search 24、repos/releases 35、arXiv 85、HN 53、DDG 30、Bing 47＝274 條 | GitHub search 後 3 查詢 403；DDG 後 2 查詢 202 空結果；Bing 5 查詢雖 200 但多數結果完全離題（蝦、momo、Muse 等），實質 0/5 可用 |
| `search-round2-ledger.json` | 2026-12-28T06:42:28.041565+00:00（=14:42:28 +0800） | 24；15×200、8×202、1×404 | DDG 8×0、arxiv_focused 1×11、official_pages 11、github_releases 4；合計 15 條 | DDG 8 查詢全 202 空結果；Microsoft logonType 舊 URL 404（後以正確 URL 重抓 200）；GitHub releases 4 全 200 |
| **Main 合計** | — | **83；69×200、10×202、3×403、1×404** | **289 條結果／release 記錄；283 個不同 URL** | 失敗清單見 1.2；202／403 不得解讀成無此類來源 |
| Lane G 追加定向 GET | 2026-12-28 | 63 次（含重複）；62×200、1×403 | 官方文件、release metadata、引用原文核實；無新增 raw 寫入 | MarkTechPost 403；Codex releases `per_page=20` 回應達本 Lane 5 MiB 上限而丟棄不用（該次 HTTP 仍 200）；OpenCode Go 與 DeepSeek 官方頁另補抓 |

- **窗設定**：ledger 寫 `start=2026-11-01`、`end=2026-12-28`，但 `epoch_end=1798502400` 實為 **2026-12-29T00:00:00Z**（等於把 12/28 全日納入）。此為日期標籤與 epoch 邊界的一天差異；本報告仍按 11/01–12/28（Asia/Taipei／研究包日期）判讀。
- **窗內篩選結果**：round1 的 arXiv 85/85、HN 53/53、GitHub 新 repo 24/24、in-window releases 35/35 都在窗內；round2 `arxiv_focused` 11/11 在窗內（2026-11-30 至 2026-12-24）。DDG／Bing 未做可靠日期篩選（例如 DDG 首輪已見 2607.07405、2603.13247 等窗舊 arXiv 結果）。
- **來源母數**：三個 ledger＋citations 中去重後 **283 個不同 URL**；其中引用查核 11、官方頁 11、GitHub repo meta 10、release 細項 4、round1 releases 35，其餘為搜尋結果／arXiv／HN。跨來源重複 16 個 URL。
- **raw 核對**：本 Lane 對 11 個 `web/raw/*` 重算 SHA-256，全部與 `citations-probe.json` 相符；其中 10 HTML、1 PDF。沒有寫入或改寫 raw。

### 1.2 具體失敗／不可用查詢

**HTTP 403（GitHub search API；0 parsed items，非不存在）**
- `agent memory mcp created:>2026-11-01`
- `coding agent subagent created:>2026-11-01`
- `agent verification ledger created:>2026-11-01`

**HTTP 202（DDG 限流／空結果，0 items，非不存在）**
- Round1：`Windows unattended agent Task Scheduler locked screen UAC 2026`、`OpenAI Codex hooks skills subagents 2026`。
- Round2 全 8：Windows Task Scheduler run whether user logged on UAC unattended agent 2026；OpenAI Codex hooks skills subagents documentation 2026；Claude Code hooks subagents documentation 2026；OPA Cedar Rego AI agent authorization policy 2026；SQLite FTS5 AI agent memory hybrid search 2026；provenance first extraction signed receipts agent 2026；agent rollout shadow canary enforce 2026；AI agent governance receipt ledger 2026 arxiv。
- Round1 DDG 前 3 查詢回 200、各 10 條（有 URL／標題，部分無 snippet），可用但未做窗篩與品質保證。

**HTTP 404（錯誤 URL，非內容不存在）**
- `https://learn.microsoft.com/en-us/windows/win32/taskschd/task-schedulerschema-logontype-tasktype-element`（round2 `win_logon_type`）。本 Lane 改用官方 `taskschedulerschema-logontype-simpletype` 與 `principal-logontype`，皆 200。

**HTTP 200 但實質不可用（Bing）**
- Round1 Bing 5 個查詢都 HTTP 200（47 items），但對「governed agent fleet」「OPA/CEL」「FTS5 memory」多回傳簡體購物／蝦／Muse 等無關頁；Windows／Codex 也只回泛用首頁。**HTTP 200 ≠ 可用檢索結果**，不應用來宣稱「查無資料」。

**Lane G 追加 GET 失敗**
- MarkTechPost 2026-12-14 報導頁 HTTP 403；DeepSeek 官方 changelog／Computer Use 文件與 Hugging Face model card 已可交叉核實 UAC／鎖屏限制與 MIT license，故不以 MarkTechPost 為關鍵證據。
- Codex GitHub releases `per_page=20` 回應超過本 Lane 5 MiB 讀取上限而 JSON 截斷；改用 `releases/latest`（HTTP 200）與 ledger 的 round1 資料，未使用該截斷 JSON。

---

## 2. URL 核實表（11 條；11/11 DIRECT_FETCH HTTP 200）

| # | URL（擷取別名） | 日期／窗內判定 | HTTP／證據類別 | 40 的主要引用點 | 裁決 |
|---:|---|---|---|---|---|
| 1 | https://harborgovcon.com/blog/what-a-governed-agent-fleet-costs → www | Published 2026-12-15；窗內 | 200；DIRECT_FETCH（HTML） | 408 depth-one sub-agents、5 日、失敗面是狀態機不是模型品質 | **支持原句**；但屬第一方單一 workload，非獨立 benchmark |
| 2 | https://github.com/Vinix24/vnx-orchestration | 頁面無日期；最新 release v1.14.0 2026-12-27 窗內；repo 自 2026-01 | 200；DIRECT_FETCH（GitHub 頁） | 確定性閘門、每派工收據、第二模型審查 | **部分支持＋重大遺漏**：hash chain 預設關閉，ledger 非 tamper-proof |
| 3 | https://techdev.fun/tools/agent-seatbelt | 頁面無發布日；查驗日 2026-12-28 | 200；DIRECT_FETCH（工具頁） | OPA/Rego 政策＋hash-chained 證據帳本＋coverage 對帳 | **支持原句**；但 phase 1、僅 2 adapters、不是 sandbox、無 benchmark、OPA 1.21 |
| 4 | https://github.com/NVIDIA/Nomos | 頁面無發布日；repo created 2026-05-22，push 2026-12-24；窗內 0 GitHub release | 200；DIRECT_FETCH（GitHub 頁） | OPA＋簽名單次 Writ＋hash-linked ledger | **支持原句但有遺漏**：另有 LLM council；Claude/Codex wrapped mode 實驗且預設停用 |
| 5 | https://bizflowai.io/blog/deepseek-v41-flash-1214-mit-weights-desktop-control | Published 2026-12-17（meta 12/17）；窗內 | 200；DIRECT_FETCH（二級 blog）＋官方 DeepSeek/HF 交叉 | 二席用 DeepSeek V4.1 Flash 1214；桌面／UAC 限制 | **官方文件支持模型／MIT／Windows 鎖屏與 UAC 阻擋**；「OpenCode Go／實際無人值守」只在官方路由與文件層面成立，未做端到端實跑 |
| 6 | https://research.perslis.com/assets/provenance-first-extraction-v2.pdf | 2026-09-14（PDF 建立日；標頭 September 2026）；**窗外** | 200；DIRECT_FETCH（PDF 25 頁） | provenance-first：簽名收據綁定來源位元組、完整性可查核 | **句子本身有支持，但窗外＋作者自述**；簽章／擷取真實性未公開、M4 authenticity 未建 |
| 7 | https://agentpractices.dev/documentation-writing/specs-design-docs/record-the-decisions-you-do-not-want-agents-to-re-propose | BP-0150 v1.1.0；updated 2026-12-04；last updated 2026-12-21；窗內 | 200；DIRECT_FETCH（HTML） | ADR superseded＋連結防舊決策被當真；2026 drift evidence 支持引用閘 | **前半支持；後半過度解讀**：頁面是 draft guideline，無 drift 實證數據 |
| 8 | https://contentintech.com/learn/system-design/strangler-fig-and-incremental-migration | Updated 2026-12-25；窗內；raw 恰 524,288 bytes（可能截斷） | 200；DIRECT_FETCH（HTML） | strangler fig 增量遷移＋anti-corruption layer 支持薄形先行／邊界翻譯 | **僅類比支持（ANALOGY_ONLY）**；教學頁、非 agent 實證，且列 migration 常見失敗 |
| 9 | https://buildwithaitoday.com/wiki/walking-skeleton | **無發布日**；概念 1999／2004；頁面提 2026 templates，不能證明窗內 | 200；DIRECT_FETCH（HTML） | walking skeleton 支持首版端到端薄切 | **概念支持但日期 UNVERIFIED**；非窗內新證據、無實證 |
| 10 | https://omega.build/blog/agent-rollout-strategies-2026 | Published 2026-04-27；Updated 2026-05-20；**窗外** | 200；DIRECT_FETCH（HTML） | 四段門 shadow→canary→percentage→full 支持三段接入形狀 | **內容支持四段門、但窗外＋類比**；四段非本案三段，且為 vendor blog |
| 11 | https://arxiv.org/html/2612.14093v1 | 2026-12-08 v1；窗內 | 200；DIRECT_FETCH（全文） | memory 治理／陳舊文件污染實證（30–37%／≥20%） | **memory 治理有部分支持；30–37%／≥20% 不在本文＝UNSUPPORTED_MISATTRIBUTION** |

### 2.1 11 條逐條核實細節（含原文短引）

**#1 Harbor — 支持，但第一方單一案例。** 網頁直抓文字：「The fleet was 408 flat depth-one sub-agents under one orchestrator」；「93 of the 169 errors, 55 percent, are team-state transitions」；以及「The failure surface of an agent fleet is not model quality. It is the state machine that decides who may act on what, and when a handoff is legal.」40 的「408 個 depth-one sub-agent 五日實錄」與引號句都有直接支持。限制：文章自稱第一方內部 export、one workload/one model/one week、0.26% error、不是 benchmark/certification；不能拿來證明 LAFE 特定 1+1+1 拓撲或成本優勢。

**#2 VNX — 收據與閘門支持；hash chain 預設關閉是重大反證/遺漏。** README 寫「Deterministic gates, a second-model review and a human decide what reaches main. Every dispatch leaves a receipt.」；並自承「The hash chain exists but is off by default per project, so the ledger is a trail you can read back, not a tamper-proof record.」；另列「Not a full security boundary」「Not proof of correctness」「Not hands-off by default」「review gates enforce process; they do not prove the code is right」。故 40 若只說「確定性閘門＋收據＋第二模型審查」可；若拿來暗示 tamper-evident ledger，必須補上 hash chain 預設關閉與非 tamper-proof。最新 v1.14.0（2026-12-27）也寫 messages 與 standing grants 預設 off。

**#3 agent-seatbelt — OPA＋hash chain＋coverage 全支持，但別當成 sandbox 或已量測產品。** 頁面：「OPA/Rego policy packs running outside the agent process」；「Append-only NDJSON with a hash chain, signed checkpoints, and Merkle roots anchored outside the ledger directory」；「Each adapter publishes a coverage manifest. After a run, the accountant reconciles the ledger against an independent ground truth; a missing record fails the run in writing.」限制：明寫「Not a sandbox... provides no isolation」；phase 1 只有 Claude Code／OpenShell 兩個 adapters，OPA 1.21（現行 OPA 1.23.3）；沒有 latency/throughput/benchmark 數字；live interactive Claude Code session 尚待 auth；OpenShell OCSF-JSON export 實測 0 records。頁面無發布日；不可外推效能或完整覆蓋。

**#4 NVIDIA Nomos — 三要件支持，但 40 省略了 LLM council 與實驗性 hook 限制。** README：「using OPA policy and an LLM council. Approved actions get a signed, single-use Writ; the executor runs exactly that.」；「Executor results are signed, rejections included, and decisions are recorded in a hash-linked ledger.」；「The executor verifies it, enforces its own local policy as a second layer, and accepts each Writ once.」限制：上下文判斷由 LLM council，不是純 OPA；「Experimental wrapped mode for Claude Code and Codex. Both Linux profiles are disabled by default.」；「A missing post-tool report leaves the outcome unknown.」；integration 決定哪些 action 走 Nomos；repo 在窗內無 GitHub release（created 2026-05-22、push 2026-12-24、stars 40）。40 可作「分離 decision/execution＋單次 Writ」形狀證據，不可當成純確定性、已量產、全覆蓋的系統。

**#5 DeepSeek V4.1 Flash 1214 — 官方文件支持存在、MIT、Windows 鎖屏/UAC 限制；二級 blog 不是唯一來源。** BizFlowAI 2026-12-17 文章引 DeepSeek changelog、Hugging Face、MarkTechPost；官方 `api-docs.deepseek.com/updates/`（2026-12-14 條目）確認 V4.1-Flash-1214 已上 Web/App/API（model id `deepseek-flash`），Computer Use 支援 DeepSeek Harness、Codex、Claude Code、OpenCode，backends 含 DSH CUA／Trycua／Codex CUA；Hugging Face model card 標示 `License: mit`。官方 `guides/computer_use/` 明寫：「Computer Use supports macOS 14 or later and Windows 11 x64. WSL is not supported. Some system apps on macOS and Windows don't support Computer Use. On Windows, a locked screen or a User Account Control (UAC) prompt can block the agent. Unlock your computer or respond to the prompt to continue.」並寫預設 `DSH_CUA_CONSENT=elicit`，若在 `claude -p` 等無人值守執行要自動同意全部 app，才設 `allow`。OpenCode Go 官方文件（`opencode.ai/docs/console/go/`）確有列出 `DeepSeek V4.1 Flash 1214`，並提示隱私／區域設定（Global 區域需上手動調整，且模型清單可能變動）。限制：BizFlowAI 是二級 SEO 文；MarkTechPost 403；官方 benchmark（OSWorld 83.3）是 82 題離線子集、coding 分數用 Claude Code harness，不能外推為任意桌面任務；40 的「第二席 Claude Code 經 OpenCode Go 跑 1214」路由存在，但**實際無人值守可用性**沒有被任何來源端到端證明。

**#6 Perslis provenance PDF — 句子有支持，但窗外＋作者自述的誠實邊界。** 摘要原文：「Every layer emits cryptographically signed receipts binding extracted rows to source bytes, so that a migration's completeness and integrity is a check-able property of the artifact rather than an assertion of the operator.」另寫每列有簽名、content-addressed receipt 與獨立 verifier。限制：報告日期 **September 2026**（建立日 2026-09-14），早於 2026-11-01；它是 Perslis Research extended technical report / arXiv preprint（非同行評審）；§10 明說 acquisition/signing 設計未公開、M4 authenticity 尚不宣稱、簽章與擷取保證目前是 author-attested，只有獨立 verifier 可查的 integrity 半邊可讀者核實。故只能作 provenance 形狀參照，不能當成 40 窗內新證據，也不能外推 agent memory 的完整性已證明。

**#7 agentpractices BP-0150 ADR — supersede 機制支持，drift 實證是過度解讀。** 頁面（draft guideline v1.1.0，updated 2026-12-04，last updated 2026-12-21，窗內）：「MUST mark a reversed decision superseded and link it to its replacement, keeping the original, rather than editing or deleting it.」「A superseded pointer, which is what stops an agent following a stale record.」另要求 agent 在 plan 引用所遵循／刻意偏離的 ADR。限制：這是 guideline，不是強制 runtime；頁面沒有 30–37%／20% 或其他 drift 量化實證，也沒有證明「ADR 已成為 agent 護欄」的採用率。故 superseded 機制支持；「2026 年 ADR 成 agent 護欄、漂移實證支持引用閘」屬將 guideline 當成實證，應降為設計建議。

**#8 contentintech strangler fig — 類比支持，非本案實證。** Updated 2026-12-25（窗內）；頁面：「you put a routing layer in front of it, build the new pieces next to it, and move traffic over one feature at a time」；「An anti-corruption layer (ACL) is a translator at the border... When the legacy system is finally removed, you delete the ACL」。風險段也寫：migration never finishes（停在 70% 最常見）、temporary code 變永久、distributed transactions、且「does not fit when requests cannot be intercepted, or when the system is so small that rewriting it takes a few weeks」。故只支持「薄形先行、邊界翻譯」的類比；非 agent 治理研究，且 raw 恰 512 KiB 可能被截。

**#9 buildwithaitoday walking skeleton — 概念支持，無日期。** 頁面：「A walking skeleton is the thinnest possible version of a new system that runs end to end. It has every major part connected... but each part does almost nothing.」警告：「If you choose the wrong architecture, the skeleton locks it in early」「does not test scale or load」。概念源自 Cockburn 1990s／2004，頁面無發布日／更新日（只有 2026 templates 一句）；不能當成 2026-11 後的新證據，也沒有實證研究。

**#10 omega.build agent rollout — 四段門內容支持，但日期窗外、且四段≠本案三段。** 頁面標題與 meta 一致：Rishav Hada, Future AGI，Published **April 27, 2026**，Updated **May 20, 2026**；摘要「agent rollout is a four-stage gate (shadow, canary, percentage, full)... Each stage answers a different eval question. Skipping one ships a production incident.」也提醒 non-determinism、silent paths、semantic cache 使 rollback 不乾淨、shadow 成本約 2 倍。限制：早於 2026-11-01，是 vendor blog/指南，不是獨立研究；把四段門類比成 40 的三段接入（登記／shadow／enforce）只能算形狀對照，不能當直接證據。

**#11 arXiv 2612.14093 — memory 治理有真實數據，但 40 的 30–37%／≥20% 不在本文。** 2026-12-08 v1（窗內）。摘要原文：「Continuous-time Signals store unbounded latent direct and propagated accumulators with exact half-life decay... UPDATE-only tombstoning and batched provenance enforce least-privilege governance.」實際數據：78 個 LongMemEval knowledge-update 的 relation signals 達 97.44% accuracy／100% rank neutrality；hard chunk filtering 使 historical/comparative 從 100.0% 降至 28.6%（McNemar p=0.0020；head-to-head vs relation_only −12.82 pts, p=0.0063）；naive retraction 汙染 63.9% shared hubs、relations 少 91.0%；hub-safe 保護 36/36、UPDATE-only tombstoning 100.0% unanimous accuracy、1.0000 provenance accuracy、zero deletes。限制：PostgreSQL 18＋pgvector/graph，不是 FTS5；作者自承 Boeing 小樣本、single indexed runs、entity vertices 仍有 32.5%（52/160）post-cutoff 泄漏、auto-salience 對 topic-shuffled benchmark 可 −0.5 pts。文中**沒有**「30–37% 答案翻轉」或「新舊並存性能降 ≥20%」；這兩數字不在全文亦不在三個 ledger。

---

## 3. arXiv `arxiv_focused` 精讀清單（8/11 篇；全在 2026-11 後）

> 全部 11 篇 published 在 2026-11-30 至 2026-12-24 之間，窗內。以下列 8 篇對本案最相關；其餘 3 篇列於 3.9。

### 3.1 arXiv:2612.19882v1 — AI Agent Governance with Formal Verification（2026-12-12）
URL：https://arxiv.org/abs/2612.19882
引文：「The model's behavior cannot be proved, but the agent harness around it is deterministic software whose decisions can be verified for every possible input; with the rules enforced there, compliance can be proved rather than merely measured.」
支持：把 SOP 寫成 Lean 正式契約、由 coding agent 產生機器檢查的 guard plugin，再做 differential testing；在 DeepSeek-Harness 上 680 held-out tasks 100% constraint satisfaction，compliant task completion 56.2%→85.2%（DeepSeek-V4.1-Flash）、56.5%→80.4%（Qwen4-35B-A3B）。**這是本案 PAVE／IOEL「把治理放在 harness 而非模型」最強同向證據。**
反證／限制：證明的是 harness plugin 對 SOP 的 compliance，不是模型行為；前提是 Lean 契約與編譯／測試正確；是 arXiv preprint，不能說成已量產或已被獨立複現。對本案：支持「表格＋CEL／攔截點」方向，但不能把 checklist 直接叫 formal proof。

### 3.2 arXiv:2612.03493v2 — Agent Control as Code: A Declarative Specification for Cross-Plane Agent Governance（2026-12-02；updated 12-09）
URL：https://arxiv.org/abs/2612.03493
引文：「an implementation-independent declarative specification, compiler contract, and lifecycle for cross-plane agent governance」「A capability-aware compiler lowers NIR to deterministic agent preflight harnesses, native authorization rules (e.g., Cedar), protected execution contracts, and durable obligation monitors.」
支持：一份 versioned declaration（H/M/T/O）→ NIR → 編譯到 preflight／Cedar／obligation monitor；有 commitment-boundary coverage、draining safety 等模型；6,144 states、TLA+ 11,114 states、720 live episodes，prose-only 造成不必要升級 19/25、6/25，preflight 降到 0/25。**支持 PAVE 的 declarative／policy-as-code 形狀與「不要散落在 prompt」論點。**
反證／限制：只降到 Cedar 範例，不是 CEL；性質成立在 stated assumptions 下；編譯器與 NIR 本身是新信任基；實證多在特定 benchmarks。對本案：支持宣告式治理，但不能把「表格＋CEL」說成此文驗證過。

### 3.3 arXiv:2612.29911v1 — Compiling Natural Language Governance into Executable Enforcement Systems（2026-12-18）
URL：https://arxiv.org/abs/2612.29911
引文：「Across 20 domains and 12k policies, our framework achieves 98.9% schema-valid compilation and 92.6% closed-loop authorization accuracy and shows that reliable agent governance depends on grounding policies in the runtime environment in which they are enforced.」
支持：NL 政策需 grounding 到環境（tool args、user attributes、session state、semantic signals）再編譯到 Cedar；支持 PAVE 意圖卡／政策編譯需要環境與見證，而非 prose-only。
反證／限制：92.6% closed-loop accuracy 代表**仍有 7.4% 不可靠**；schema-valid ≠ 語意正確；針對 Cedar，不是 CEL／表格。對本案：PAVE 要把「政策編譯」列為待驗元件並預設 fail-closed，不能把 98.9% schema-valid 當成授權正確率，也不能引用 92.6% 當 CEL 已驗。

### 3.4 arXiv:2612.40629v1 — Memory Is Not Permission（2026-12-24）
URL：https://arxiv.org/abs/2612.40629
引文：「The fundamental problem is that systems conflate the informational use of memory with authority over tool arguments.」「ATLAS-Scope... separates memory content from executable authority... prevents authority from expanding during derivation, and mediates sensitive arguments before execution.」
支持：長期記憶可被污染、篡改、過時；摘要／合併／更新／replay 可讓 derived memory 行使來源未授權的權力（authorization amplification）；ATLAS-Scope 用 argument-level authorization receipts、限制推導膨脹，在 10 model-dataset panels、5 models、3 attacks 上平均 UTCS 0.84%、BTS 95.56%，8 panels UTCS 0%。**直接支持 CAME 的寫入閘／provenance 必須和執行權限分離。**
反證／限制：0.84% 不是 0；benchmark／攻擊族有限，不代表 CAME 或 FTS5 可防；仍是 preprint。對本案：CAME「記憶是索引、帳本是真相」不夠，還要「記憶不是 permission」：記憶只能提供資訊，不能派生工具權威。

### 3.5 arXiv:2612.41397v1 — Cross-Carrier Composition Attacks（2026-12-24）
URL：https://arxiv.org/abs/2612.41397
引文：「two modified components from different carriers each pass their own security review and cause no violation individually, yet violate a security boundary when used together in a single task.」「Across all three carrier pairings, the attacks constructed by CrossCraft succeed in 50.8% of the runs on a held-out model...」
支持：skills／memory／MCP tools 的組合攻擊面；元件級審查不足；CrossCraft 自動化紅隊，攻擊成功 50.8%，且改動元件在原本任務只掉 2.8% 絕對完成率、仍躲過 SOTA 單載體偵測器。**直接反證「每個部件各自合規 / 各自 gate 過就安全」的假設，打擊 PAVE 兩攔截點、CAME memory+skill、LAFE MCP/skills 組合。**
限制：只測三種 carrier、紅色團隊方法、held-out 模型；防禦未在此文給出完整解法。對本案：必須新增跨技能／記憶／MCP 的 composition 測試（joint policy、taint/authority 不可組合放大），不能只做單件 review。

### 3.6 arXiv:2612.41368v1 — RSI-Galaxy: Evolve, Scale and Internalize Harness for General Agents（2026-12-24）
URL：https://arxiv.org/abs/2612.41368
引文：「the surrounding agent harness — the scaffold governing prompts, planning, tools, memory, and context engineering」「a recursive self-improvement framework unifying three coupled stages」「bounded Generate → Analyze → Evolve loop」
支持：harness 模組（Prompt/Plan/Tool/Memory/Compact）可按任務演化，但有界的 GAE loop；1,000+ MCP services、10,000+ tasks；在 DeepSeek-V4.1-Flash-1017 上 AutomationBench +6.33pp、MCPMark Verified +5.51pp、SkillsBench +4.79pp；Codex avg +4.48pp。支持 LAFE 的「harness 比裸模型更重要」與 RSI 需要邊界。
反證／限制：它改的是 prompt/plan/tool/memory/compact，且把成功軌跡 distill 進模型權重（內部化），比 40 所稱「RSI 只改執行控制面、季度封頂 pass」更廣；未評估治理、安全、授權或回歸風險；分數依模型／benchmark。對本案：若要限定 RSI 只改 execution control plane，需以程式與政策強制，不是靠描述；memory/prompt 變更應列高風險。

### 3.7 arXiv:2611.40820v1 — One Policy, Four Interception Points（2026-11-30）
URL：https://arxiv.org/abs/2611.40820
引文：「Operators expect one policy to mean the same thing at all four.」「77% of drivable cases cannot be carried by the hook mode」「for an integer argument of magnitude 2^53 or more, the hook bridge never consulted the PDP」
支持：同一 policy 在 SDK／MCP／egress／coding-agent pre-tool hook 四個攔截點做 differential testing；大多數可驅動案例 hook 模式無法攜帶，且大整數參數使 hook bridge 未詢問 PDP（fail-closed 時被拒但無 decision record；fail-open 時未被阻止，只記 evidence gap）；median latency SDK 39.5ms、hook 43.9ms、egress 54.7ms、MCP 91.8ms。**直接支持本案「兩攔截點＋單一政策面」需做跨點等價與 coverage 測試。**
限制：只是一個系統 Oathpost、一台筆電；部分 MCP 差異是 adapter config；是 preprint。對本案：不能假設 PAVE 在派工邊與記憶邊的同一條表格／CEL 會在所有 hook/工具邊界得到相同決策；要測 fail-closed/fail-open、格式邊界、無決策記錄。

### 3.8 arXiv:2612.14093v1 — Living, Governed Agent Memory in PostgreSQL（2026-12-08；40 引用）
URL：https://arxiv.org/abs/2612.14093（HTML：https://arxiv.org/html/2612.14093v1）
引文：「Continuous-time Signals store unbounded latent direct and propagated accumulators with exact half-life decay... UPDATE-only tombstoning and batched provenance enforce least-privilege governance.」「relation signals reach 97.44% accuracy with 100% rank neutrality, while hard chunk filtering reveals a destructive-overwrite cliff on historical/comparative queries (100.0% to 28.6%, McNemar p = 0.0020).」
支持：過時／retracted 來源、跨時代共享 hub、破壞式覆寫、schema drift 都是真問題；非破壞式 UPDATE-only tombstone＋provenance＋hub-safe retraction 有具體數據；source retraction 不能盲目傳播到跨時代 hub。
限制與反證：不是 FTS5（PostgreSQL + pgvector/graph）、沒有工具權限／argument authorization 控制、Boeing 樣本小、單次 indexed run、entity vertex 仍泄漏 32.5%；且**無 30–37%／≥20% 數字**。對本案：支持 CAME 的「不刪歷史、supersede 指標、hub-safe、as-of 查詢」形狀，但不支持把 30–37%／≥20% 歸給它，也不證明 FTS5 能達到相同效果。

### 3.9 focused 中未入 8 篇的 3 篇（篩過但非主證據）
- **2612.41406v1 Memory in the Last Place**（12-24）：prepaid loss account＋last-place memory；larger LLM net 0.461 solved functions per failed one（95% CI 0.346–0.576）；與 CAME 有界記憶風險相關，但非 permission/governance 主證。
- **2612.33947v1 ProgramBench Pro**（12-21）：37 mature apps、best 69.1、7 models <35；點出 desktop visual interaction 與剩餘時間誤判；可作 IOEL 桌面限制旁證，非治理研究。
- **2612.40654v1 Scout**（12-24）：production SQL Server bug finding、telemetry-gated 多代理流程；與本案生產驗證較遠，未選。

---

## 4. 官方頁與 GitHub releases 事實表

### 4.1 實際版本／現況

| 對象 | 本次查到的實際版本／狀態 | 官方功能與限制（只列文件有寫的） | 對本案的意義 |
|---|---|---|---|
| **OPA** | v1.23.3（2026-12-16）；repo 12652 stars、Apache-2.0；窗內多版 | 通用宣告式政策引擎；Agent Tool Calling 文件：harness 是 PEP、OPA 是 PDP；OPA 只回決策，**不自己執行工具**；v1.23.3 修補 glob.match 規則索引繞過、json.is_valid Wasm 記憶體、object comprehension 等安全問題（影響至 1.23.2） | 支持 PAVE 的 PDP/PEP 分離；但 OPA 1.21（agent-seatbelt phase 1）已落後，不能推論相容性；本案選 CEL 後，OPA 只能作形狀參照 |
| **Cedar** | `cedar-policy/cedar` v4.16.0（2026-12-16）；release body 寫 Cedar Language Version **4.7**，但 docs.cedarpolicy.com 頁面本次仍寫 **Version 4.6**（官方頁落差，需標明） | 授權政策語言；principal/action/resource/context；entities/schema 驗證；RBAC/ABAC；政策與應用程式碼分離；官方列出 partial-eval/permissive-validate 等未來可能 deprecate；4.16 加 trailing commas 等 | Cedar 是成熟政策語言，但 40 現行口徑已砍出 runtime；本 Lane 未見 CEL 官方文件，故不能把 Cedar 實證移花接木成 CEL 實證 |
| **SQLite FTS5** | 無獨立 FTS5 版本；官方頁為現行 SQLite FTS5 文件；自 SQLite **3.9.0（2015-10-14）** 內建於 amalgamation；contentless-delete 自 **3.43.0** | 全文檢索 virtual table；MATCH/=/table-valued；phrase/prefix/NEAR/column filter/boolean；tokenizers unicode61/ascii/porter/trigram；內建 `bm25()`、`rank` 排序、`highlight()`/`snippet()`；external content/contentless/contentless-delete；`secure-delete` option | 支持 CAME 一期輕量「詞彙檢索」；**不是向量／語意 embedding 引擎，也不是權限或真相層**；external content 一致性由使用者自行維持 |
| **Windows Task Scheduler** | Windows API（Win32 taskschd）；官方頁需 Win Vista/Server 2008+ | 可自動執行例行任務；`Principal.LogonType`：Password（註冊時供密碼）、S4U（不存密碼、**無網路／加密檔存取**）、InteractiveToken（**必須已登入、只在 interactive session**）、ServiceAccount/Group；`InteractiveTokenOrPassword` 不建議新用；錯誤 schema URL 404 後以正確頁核實 | 可支援部分無人登入排程，但不是「任意 agent 無人值守」；S4U 網路／加密限制、InteractiveToken 登入限制與 UAC 是 host gate 必測項 |
| **Microsoft UAC／Administrator protection** | Win11/Win10/Server 2016–2025 UAC 文件現行；Administrator protection 為 Win11 功能 | UAC elevation prompt 走 secure desktop，只有 Windows processes 可存取；admin approval 需使用者 consent 或 credentials；Administrator protection 要求明確使用者核准／Windows Hello；沒有官方「agent 自動按同意」能力 | 支持 40 風險欄「UAC 無程式可代按」的形狀；不支援「全鏈零 UAC」在任意需要提權任務上已成立 |
| **Codex** | GitHub latest stable `rust-v0.180.0`（2026-12-23）；latest prerelease `rust-v0.181.0-alpha.32`（2026-12-27）；README 為 Apache-2.0 開源 CLI | 見 4.2：hooks、subagents（local 預設啟用）、skills（SKILL.md）、sandbox（macOS Seatbelt/Linux bwrap/WSL2/Windows MXC 或 elevated legacy） | 支持 LAFE 第一席原生能力；Windows 無人值守仍有 MXC build／UAC／權限 profile 限制；alpha release 不可當穩定基線 |
| **Claude Code** | GitHub latest stable `v2.1.358`（2026-12-24）；npm 安裝已 deprecated，官方推 native installer | 見 4.2：hooks（shell/HTTP/MCP/prompt/subagent）、subagents（獨立 context/tool/permission）、skills（SKILL.md open standard）、Bash sandbox（**預設關閉、官方稱非安全邊界**） | 第二席/checker 可用 hooks/subagents/skills；不能把 Claude Bash sandbox 當硬隔離；hooks/本地 MCP 在 sandbox 外 |
| **OpenCode** | GitHub stable `v2.6.7`（2026-12-22）；native CLI preview `cli-rs-v0.1.0-preview.10`（2026-12-26，pre-release） | V2 docs：agents（`.opencode/agents/*.md`，primary/subagent）、skills（`.opencode/skills/<id>/SKILL.md`，可相容 `.claude/skills`/`.agents/skills`）、permissions（allow/deny/ask，無規則時 ask）、policies（binary、只收緊、無命中則 allow、Console 可下發）；plugins 可加 hooks（僅 docs 提到，未見 OS sandbox 文件）；network 頁只講 proxy | 紙面第三席或備援可以；V2 permissions/policies 不是 OS sandbox；本次未找到 OpenCode 原生 OS 隔離文件；hooks 細節不足 |
| **OpenCode Go／DeepSeek** | OpenCode Go 方案 Go $10/mo、Go Plus $40/mo（頁面現行）；Go 模型清單有 **DeepSeek V4.1 Flash 1214**（清單可能變動）；DeepSeek V4.1-Flash-1214 2026-12-14 上線、HF MIT | DeepSeek 官方 Computer Use：Windows 11 x64、WSL 不支援、鎖屏／UAC 會阻擋；DSH_CUA_CONSENT 預設 elicit；Go 頁提示 DeepSeek 1214 的 Global 區域需調整隱私設定 | 40 說「Claude Code 經 OpenCode Go 跑 1214」在供應目錄層面**有官方支持**；但不等於端到端無人值守、配額或第二席獨立性已驗證 |

### 4.2 Codex／Claude Code／OpenCode 的 hooks、subagents、skills、sandbox 對照

| 能力 | Codex（官方 docs；learn.chatgpt.com/docs） | Claude Code（code.claude.com/docs/en） | OpenCode（opencode.ai/docs） |
|---|---|---|---|
| **Hooks** | 有 lifecycle framework；可跑 scripts 或 MCP tools；事件含 PreToolUse、PermissionRequest、PostToolUse、SubagentStart/Stop、SessionStart/End 等；PreToolUse 可 block/rewrite；非 managed hook 需 review＋trust（記 hash），新／改 hook 會被 skipped；background hook 不能 block/approve/rewrite，最多 8 並發；`--dangerously-bypass-hook-trust` 可繞 trust 審查（官方說明） | 有；shell commands、HTTP、MCP tool、LLM prompts、subagents 皆可當 hook；PreToolUse 可 block；exit code 2 在 permission rules 前擋下；SubagentStart/Stop 等；**command hooks 與 local MCP servers 在 sandbox 外，擁有與你相同權限** | Plugins docs 明確說插件可加 tools、**hooks**、integrations、commands、agents；未在本次抓到的 docs 找到完整 hook event/安全模型；不要把 plugin hooks 當成已驗證 sandbox control |
| **Subagents** | 目前本地 Codex releases 預設啟用 subagent workflows；可平行 specialized agents、自訂 model/instructions；subagents **inherit 當前 sandbox policy 與 approval settings**（含 `/permissions`、`--yolo`）；非互動新 approval 失敗會回報；非獨立安全邊界，耗更多 token | 有 custom subagents（Markdown＋YAML，frontmatter 可 tools/disallowedTools/model/permissionMode/hooks/skills/isolation 等；需 v2.1.281+）；每個 subagent 有自己 context、system prompt、tool access、permission rules；背景 subagent 另有工具過濾；subagent 報告內容掛上「無你的權威」標頭 | 有；`.opencode/agents/<name>.md`，frontmatter `mode: subagent`，可指定 model、permissions（例：edit/shell deny 的唯讀 reviewer）；project/global agents；audit 對 subagent action 有 action `subagent` |
| **Skills** | 官方 open agent skills standard；目錄含 `SKILL.md`（必要 name/description）＋可選 scripts/references/assets；progressive disclosure；CLI 0.176.0 起預設初始只列 name/location、不列 description；初始 skill list context 上限約 2% 或 8k chars；可 explicit `/skills`/`$` 或 implicit | `SKILL.md`＋instructions；SKILL.md 內容按需載入；支持 supporting files/scripts；可 invoker control、subagent execution、dynamic context injection；hooks 可設在 skill frontmatter；sandbox 開啟時子目錄 nested skills 可能不載入（官方 note） | `.opencode/skills/<id>/SKILL.md`，可附 scripts/references；自動發現 global/project 及 `.claude/skills`、`.agents/skills`；skill 權限用 action `skill`＋skill ID（allow/deny/ask）檢查；HTTP catalog 也可加來源 |
| **Sandbox／隔離** | 預設 permissions mode 會 sandbox；macOS 用 Seatbelt、Linux/WSL2 用 bubblewrap、Windows native sandbox（MXC 建議，需 Win11 24H2 build 26100.9278 或 25H2 26200.9278；legacy elevated 需 admin-approved setup，UAC 被拒絕即失敗；unelevated 較弱網路隔離且不支援 denied read paths）；sandbox 套用到 spawned commands/child processes；approval 另控 | **Bash sandboxing 預設關閉，要自己開**；官方明寫「Bash sandboxing isn't a security boundary」— malicious repo 可重跑命令繞過，需 container/VM 才能限制 Claude Code 本身可達範圍；command hooks、local MCP servers 在 sandbox 外；PowerShell/Bash permission 規則也非安全邊界 | 本次文件未見 OS sandbox；permissions 是 per-agent tool rules，無規則時 ask；policies 是 binary、只收緊、**無命中時 allow**，由 Console 或本地設定；network docs 僅 proxy/NO_PROXY；不能宣稱有 kernel sandbox |

> 官方頁狀態補充：Codex `hooks`、`subagents`、`build-skills` 頁面本次未見明確 maturity 標籤；`feature-maturity` 只列定義（Under development／Experimental／Beta／Stable／Deprecated）而無逐功能表。故本報告不說這些功能是 Stable，只說「官方文件有列、有實作痕跡（repo tree 有 hooks/skills/windows sandbox 檔案）」。OpenCode Go 頁明示模型清單可能變動。

---

## 5. 對本案五件的 12 條外部交叉比對

> 以下每條分「支持形狀／反證或限制／尚未證明／門檻調整」。只提研究與門檻，不施工。

**G-01｜PAVE：表格＋CEL 唯一執法面（單一政策面 ≠ 跨攔截點等價）**
- 支持形狀：OPA 官方 Agent Tool Calling 把 harness 當 PEP、OPA 當 PDP；ACaC（2612.03493）與 TAP（2612.19882）都支持在 harness/preflight 放 deterministic policy，而非只靠 prompt。
- 反證／限制：2611.40820 實測四個攔截點不一致，77% 可驅動案例 hook mode 帶不動，且 ≥2^53 整數令 hook bridge 完全未詢問 PDP；這直接反駁「一條政策在所有攔截點等價」。
- 尚未證明：CEL／表格本身沒有在本次外部來源中受測；沒有 coverage manifest、fail-closed/fail-open 日誌、超大整數／編碼／巢狀參數的測試。
- 門檻調整：PAVE 必須要求「每個動作路徑都有攔截或明確 typed deny」；未詢問 PDP 或無 decision record 直接算硬門違規；加入跨點 differential test 與 coverage 分母，不以「唯一執法面」當已證明。

**G-02｜PAVE：見證／checklist 取代求解器（不要把 checklist 當 formal proof）**
- 支持形狀：TAP 顯示 harness 的 deterministic decisions 可被形式化證明（Lean 契約＋機器檢查 guard＋differential testing）；ACaC 支持 declarative specification／preflight／obligation monitor。
- 反證／限制：NL→Cedar 編譯只有 92.6% closed-loop authorization accuracy（2612.29911）；TAP 的前提是 Lean 正式契約與正確編譯，且模型行為不可證明；checklist 沒有證明義務。
- 尚未證明：PAVE 的「共同可行見證」是否足以涵蓋不可逆操作；沒有獨立 proof 或等價 differential test。外部沒有支持「checklist 可取代求解器」的實證。
- 門檻調整：把 witness 分級（checklist／differential test／machine-checked proof）；不可逆／高風險工單至少 differential test 或更強，並保留 fail-closed；不要把「見證」寫成已證明。

**G-03｜PAVE×CAME：記憶不是權限（本案最應補的邊界）**
- 支持形狀：2612.40629 直接支持把「記憶內容」與「可執行權威」分開，argument-level authorization receipts 阻止 authority expansion；CAME 的 provenance／寫入閘與此同向。
- 反證／限制：derived memory（摘要／合併／更新／replay）可放大權威；2612.41397 更顯示跨 memory/skill/MCP 的組合攻擊 50.8% 成功、單載體 detector 被躲過；故 CAME 的「記憶是索引、帳本是真相」仍不足以阻止記憶驅動未授權工具參數。
- 尚未證明：CAME 寫入閘能否真正做 argument-level 授權、能否阻止跨載體權限合成；FTS5 或 provenance 本身皆非 permission。
- 門檻調整：任何執行敏感工具參數都必須由 PAVE 以 lease/授權收據裁決，記憶僅供資料；記憶推導不得升級權限；新增「兩元件單獨合規但組合越權」回歸測試與 composition coverage 分母。

**G-04｜CAME：FTS5 是詞彙搜尋，不是語意 embedding／權限層**
- 支持形狀：SQLite FTS5 官方支援全文 MATCH、phrase/prefix/NEAR/column/boolean、BM25/rank、trigram 等 tokenizer、contentless/external content；適合單機一期「嵌入程序內的詞彙召回」。
- 反證／限制：FTS5 文件沒有任何 vector/embedding 或授權能力；external content 的一致性由使用者自行維護，且 contentless delete 有版本／更新限制；2612.14093 使用的是 PostgreSQL + pgvector + graph + Signals，不是 FTS5。
- 尚未證明：CAME 語料上的召回率／誤召回、過時與衝突過濾、Hindsight 替換的門檻；「FTS5 嵌入召回」若指語意 embeddings，本次來源不支持 FTS5 有該功能。
- 門檻調整：把名詞釘清楚：若只是內嵌式全文檢索，寫「內嵌 FTS5 詞彙召回」；若要語意召回，另列 embedding/vector 元件與量測；保留 recall failure 計數與 stale/as-of 測試，不以 FTS5 取代記憶真相。

**G-05｜CAME：provenance／supersede／不可破壞歷史（有支持，也有資料外洩反證）**
- 支持形狀：Perslis PDF 支持以簽名收據綁定來源位元組、獨立 verifier；ADR BP-0150 支持 superseded 指標保留原記錄；2612.14093 支持 UPDATE-only tombstone、batched provenance、hub-safe retraction。
- 反證／限制：Perslis PDF 日期為 2026-09（窗外）、簽章／擷取不公開、誠實承認 authenticity 未建；2612.14093 自承 entity-vertex 仍 32.5% 泄漏、小樣本單 run；ADR 網頁沒有 drift 實證，且 40 的 30–37%／≥20% 不在 14093。
- 尚未證明：CAME 五層規矩能否防止跨時代 hub 汙染、as-of 查詢泄漏與外部 verifier 獨立性；「源礦封存」是否足夠避免舊新混用。沒有證據支持窗外的 PDF 或 undated walking skeleton 是 2026-11 後新成果。
- 門檻調整：每筆記憶以 source hash＋verifier 檢查；舊版保留＋superseded 指標，不覆寫；加 as-of／belief-time leakage 測試；把「30–37%／≥20%」改成 14093 的實際數字或刪除。

**G-06｜IOEL：Windows 無人值守／UAC（官方事實支持「未解」，不支持「已零 UAC」）**
- 支持形狀：Microsoft UAC 文件（secure desktop、consent/credential prompt、Administrator protection 需明確核准／Windows Hello）、DeepSeek 官方（Windows 11 x64、WSL 不支援、locked screen/UAC 可阻擋）、Task Scheduler logonType（S4U／Password／InteractiveToken／ServiceAccount 限制）共同支持 40 風險欄「宿主層最大未解」。
- 反證／限制：沒有官方 API 讓 agent 代按 UAC；需提權的任務在無人值守下本質上要預先安裝／服務化或人工核准；DeepSeek DSH 的 `DSH_CUA_CONSENT=elicit` 預設要 app 逐一同意，無人值守要改 `allow`（等於放寬全部 app 同意）；Codex Windows sandbox MXC 需特定 Win11 builds，legacy elevated 需 admin 核准且 UAC 被拒失敗；Claude sandbox 也不是安全邊界。
- 尚未證明：目標 PC 上睡眠／Update 重啟／鎖屏／冷啟／多螢幕／UAC 下的全鏈無人值守；「三硬測」（無人登入照跑、全鏈零 UAC、Orca 全關照跑）沒有任何一項由本次外部資料證明已通過。
- 門檻調整：宿主門須列帳戶／Task Scheduler logonType／是否需網路或加密檔（S4U 限制）／鎖屏／UAC 例外；把 UAC 分成「安裝期一次性註冊」與「執行期零 UAC」，後者才可宣稱；需有實測 soak 與外部心跳證據，未過前只准 shadow／研究標籤。

**G-07｜IOEL／LAFE：policy engine ≠ sandbox；隔離需獨立驗證**
- 支持形狀：Codex 平台原生 sandbox 有 macOS Seatbelt、Linux/WSL2 bwrap、Windows MXC/elevated/unelevated；Claude 有可選 Bash sandbox；agent-seatbelt 明說它只做 policy＋evidence、No sandbox。
- 反證／限制：Claude 官方明寫 Bash sandbox **不是 security boundary**，惡意 repo 可讓 Claude 在 sandbox 外重跑命令；command hooks 與 local MCP servers 在 sandbox 外；OpenCode 本次文件未見 OS sandbox，且 policies 無命中時 allow；OPA/Nomos/seatbelt 本身都不提供隔離。
- 尚未證明：Hermes／Orca／各席是否真正隔離；MCP/skills 外掛是否能繞過 sandbox；Windows 隔離在非 MXC build 的可靠性。
- 門檻調整：高風險或不可信工具一律放 VM/container／低權限帳戶；各席 sandbox 做 adversarial escape/child process/hook/MCP 測試；不要以 policy engine 或 permission rules 的存在宣稱 sandbox；OpenCode 若要上席，先補預設 deny 的 permission/policy 與隔離測試。

**G-08｜SPFR：零權限投影（無外部直接證明，但 UI/接受面是攻擊與權威邊界）**
- 支持形狀：零權限、只讀投影與 40「臉是第二系統即膨脹」的設計一致；沒有外部來源反對 read-only facade 概念。
- 反證／限制：沒有外部研究直接驗證 SPFR 零權限；2612.41397 顯示 memory/skill/MCP 的內容污染與跨載體組合會放大風險，若 SPFR 呈現未清洗文字或把 self-report 當已驗收，可能成為 prompt injection／誤導 Owner 的介面；Owner 的接受／拒絕仍需獨立帳本權威。
- 尚未證明：SPFR 是否真的 OS/憑證層零權限、是否不寫任何狀態、投影是否帶來源/證據等級/四態；是否做到 untrusted content 與 instruction 分離。
- 門檻調整：SPFR 服務帳戶零寫入／零 secrets；所有投影欄位帶 source hash、證據等級、四態與「未驗收」水印；display 不得作為 completion 依據；Owner accept/refuse 另記事件，不把「已顯示」當成「已證明」。

**G-09｜LAFE：第二席 checker 獨立性／第二模型審查（命名不保證獨立）**
- 支持形狀：VNX 以第二模型在 exact commit 審查、高風險需兩者皆過；Harbor 有 deterministic review/rebase gates；Nomos 把 decision 與 executor 分離並要求 signed single-use Writ；支持 40 的 Maker≠Checker 形狀。
- 反證／限制：DeepSeek 官方所有 coding-agent 分數用 Claude Code harness、OSWorld 是 82 題離線子集；同一供應／同一 harness／同一模型族會有相關失敗；VNX 的 review gates 自認不證明 code 正確且預設 advisory；Nomos 用 LLM council 非純確定性；2612.41397 元件級審查可被組合攻擊繞過。
- 尚未證明：LAFE 第二席在真實工單上的獨立性、假警報率、缺陷偵測率；第二席用 OpenCode Go/Claude 跑 1214 是否真能脫離同一失敗模式；CAR/成本門檻。
- 門檻調整：checker 要不同模型／不同 harness（或明標 bounded，不算獨立）；釘版本與 prompt；blind paired 實測；以 exact-commit receipt 記錄 review；未達 ≥20 件樣本前不宣稱升格／節省；「第二席」不能只因名字不同就視為獨立驗收。

**G-10｜LAFE：艦隊／狀態機失敗面（Harbor 支持協調層，但不支持任意拓撲）**
- 支持形狀：Harbor 408 depth-one 實錄顯示 93/169（55%）錯誤是 team-state transitions，作者結論「failure surface 不是模型品質，而是狀態機／handoff 合法性」；支持 40 重視派工邊、lease、typed 狀態與 deterministic gates。
- 反證／限制：Harbor 是單一 workload、單一模型、5.77 日、第一方 export、error rate 0.26%，不是 benchmark；它也說 fan-out 便宜、cap 個別 agent 而非 fleet；408 廣淺艦隊和本案「一常駐＋一按需＋一紙面」不是同一拓撲。該文還指出 coordination wait 38.4 agent-hours > shell execution 29.0h、peak 時段占 76.9% spend。
- 尚未證明：LAFE 的 1+1+1 或單席基線在真實工單上比單席更可靠／更便宜；5 分鐘停滯、20 touches/mo 等門檻沒有外部樣本；五件其他件不因艦隊失敗而受影響的隔離。
- 門檻調整：把 handoff 時長、stale revision、wait hours、per-agent cost、spawn 成本分開入帳；先做單席 vs 第二席同題配對，樣本足夠才升；不要把 Harbor 408 的 55% 直接搬成 LAFE 的成效或成本承諾。

**G-11｜LAFE／PAVE：收據與 hash chain（append-only ≠ tamper-evident）**
- 支持形狀：agent-seatbelt 用 OPA/Rego、hash chain、signed checkpoints、Merkle roots 外部錨、coverage manifest 與 independent ground truth，missing record 直接 fail run；Nomos 用 signed single-use Writ／nonce／executor 驗證／hash-linked ledger；VNX 每 dispatch 收據。這些支持「每派工收據＋覆蓋對帳」的正確形狀。
- 反證／限制：VNX hash chain **預設關閉**，自認 ledger 非 tamper-proof；agent-seatbelt 是 phase 1、只有 2 adapters、無 benchmark、不是 sandbox，OPA 1.21 非現行；Nomos wrapped Claude/Codex 是 experimental、Linux profiles 預設停用、缺 post-tool report 時結果 unknown；OPA 只給決策不執行。
- 尚未證明：AES 單一收據帳是否具 append-only 不可竄改性、是否有外部錨／獨立 verifier、是否覆蓋 denied 與 dropped actions；五件是否真的共用同一權威根而不產生第二帳本。
- 門檻調整：若要宣稱 tamper-evident，必須 hash chain 預設 on＋外部 anchor／checkpoint 簽章＋獨立 verifier；coverage manifest 與 missing-record hard fail 列入月門檻；否則只准叫 append-only audit trail。不要引用 VNX 的 receipt 當 hash-chain 證據。

**G-12｜LAFE：RSI／自改範圍（外部 RSI-Galaxy 比 40 的邊界更廣）**
- 支持形狀：2612.41368 支持 harness 的 Prompt/Plan/Tool/Memory/Compact 會顯著影響 agent 表現，且有界 GAE loop 可在多 MCP/task 上提升；支持 40 的「harness 是重要控制面、RSI 要有界」。
- 反證／限制：RSI-Galaxy 不只改執行控制面，也改 prompt/plan/memory 並把通過軌跡 distill 進模型權重（Internalize），且沒有安全／治理評估；與 40 所稱「RSI 只改 execution control plane、季度封頂 pass、過回歸題集才留」的邊界不同。
- 尚未證明：40 的 RSI 限制是程式強制還是紙面願望；回歸題集能否偵測授權／政策回歸；記憶或 prompt 自改是否可能繞過 PAVE；「季度封頂」是否可被時間或 legacy 繞過。
- 門檻調整：治理核心與政策／帳本語意列不可自動改；RSI 變更按模組列 diff inventory；memory/prompt/model 蒸餾分開審查；每次 pass 必跑安全＋授權＋回歸題集，未過回滾；不要把 RSI-Galaxy 的效能增益當成本案治理安全的證據。

---

## 6. 與 39／40 引用逐條判真／過度解讀

> **39 號**：檔內 0 個外部 URL；因此沒有可逐條核對的 11 URL 引用（其 Cedar／OPA／Hindsight／FTS5 等為選型主張，不是 URL 引文）。以下逐條對 40 §十、§十四、§十五與相關行。

| 40 引用／主張（濃縮） | 來源 | 判定 | 說明（判真／過度解讀／限制） |
|---|---|---|---|
| 408 個 depth-one sub-agent 五日實錄；失敗面是狀態機不是模型品質 | Harbor #1 | **SUPPORTED（第一方）** | 原文支持 408 depth-one、5.77 日、93/169（55%）state-transition；但只是一個 workload／模型／週，非獨立 benchmark；不能直接推論 LAFE 任何拓撲 |
| VNX 以確定性閘門＋每派工收據＋第二模型審查運行 | VNX #2 | **SUPPORTED，但有重大遺漏** | 原文支持三項；另明載 hash chain 預設關閉、非 tamper-proof、非完整安全邊界、不證明正確、預設 human-gated |
| agent-seatbelt 以 OPA 政策＋hash-chained 證據帳本＋覆蓋對帳為核心 | seatbelt #3 | **SUPPORTED** | 原文逐字支持；但 phase 1、僅 2 adapters、不是 sandbox、無 benchmark、OPA 1.21、live Claude session pending、頁面無日期 |
| NVIDIA Nomos 以 OPA＋簽名單次 Writ＋hash-linked 帳本執行 | Nomos #4 | **SUPPORTED，但省略 LLM council 與實驗性限制** | 原文支持三項；另有 LLM council、wrapped Claude/Codex experimental 且 Linux default disabled、缺 post-tool report 時 unknown、integration 決定覆蓋範圍 |
| 「外界無整包同形產品」 | 無特定來源 | **UNVERIFIED（否定存在宣稱）** | 此次只查 11 URL＋有限搜尋，未做全市場/專利/私有產品掃描；不能由有限 ledger 推出「無」 |
| §五 LAFE 第二席 Claude Code 經 OpenCode Go 跑 DeepSeek V4.1 Flash 1214 按需；§十 Windows 宿主 UAC 為最大未解 | DeepSeek #5＋官方 | **SUPPORTED（供應目錄／限制）＋端到端未證** | DeepSeek 官方確認模型／MIT（HF）／OpenCode Go 清單有 1214；官方明載 Windows 鎖屏／UAC 阻擋、WSL 不支援、DSH consent 預設 elicit；但「實際無人值守第二席可跑」未實測，OpenCode Go 隱私區域設定與清單變動需列風險 |
| §十五 provenance-first 以簽名收據綁定來源位元組、完整性成可查核性質 | Perslis #6 | **SUPPORTED（句子）＋OUT_OF_WINDOW** | 原文有 signed receipts／verifier；但 2026-09（窗外）、作者自述、簽章與擷取不公開、M4 authenticity 未建；只能作形狀背書 |
| §十五 ADR 以 superseded 標記＋取代連結防舊決策被當現行真理；2026 年 ADR 成 agent 護欄、漂移實證支持引用閘 | agentpractices #7 | **PARTIAL／OVERREAD** | supersede 機制有明文；頁面是 draft guideline（12-04 updated，12-21 last updated），沒有 drift 量化實證；「成護欄／漂移實證」超出頁面 |
| §十五 strangler fig 增量遷移＋anti-corruption layer 支持薄形先行與邊界翻譯 | contentintech #8 | **ANALOGY_ONLY** | 概念支持（one feature at a time、ACL translator）；非 agent 實證、無數據；頁面自列停在 70%、temporary code 變永久、不能攔截請求時不適用；raw 可能截斷 |
| §十五 walking skeleton 支持首版端到端薄切 | buildwithaitoday #9 | **CONCEPT_SUPPORTED／UNDATED** | 頁面支持 thinnest end-to-end；但無日期（概念 1999/2004），不能算窗內新文；也警告錯誤架構會鎖死、不測 scale/load |
| §十五 agent rollout 四段門 shadow→canary→percentage→full 支持三段接入形狀 | omega.build #10 | **OUT_OF_WINDOW＋ANALOGY** | 內容確為四段門（Apr 27 / May 20 2026），但早於 11/01；四段非本案三段；vendor blog，非獨立研究 |
| §十五 陳舊文件污染實證（過時檢索翻轉 30–37% 答案、新舊並存性能降 ≥20%）直接支持源礦封存＋只引用基線 | 掛 arXiv 2612.14093 #11 | **UNSUPPORTED_MISATTRIBUTION／UNVERIFIED** | 14093 全文與三個 ledger 均無 30–37% 或 ≥20%；實際是 97.44% relation accuracy、100.0→28.6% historical/comparative cliff、63.9% hub poison、91.0% relation drop、32.5% entity leakage；14093 甚至不是 FTS5/源礦封存研究。此句不得掛 14093，需刪或另補來源 |
| §十五 14093 支持 memory 的 lifecycle 治理（stale/retraction/least-privilege） | arXiv 2612.14093 #11 | **PARTIAL_SUPPORTED** | 論文確實支持 stale/retraction/hub-safe/UPDATE-only/provenance 的形狀與數字；但是 PostgreSQL 不是 FTS5、無 permission 控制、小樣本／單 run／32.5% leakage 自承；preprint 非同行評審 |
| §十侵入：「外部同向證據（2026-12 查證 6 組）」作為形狀背書 | 多源 | **MIXED** | 有些是實錄/論文（Harbor、14093、ARXIV），有些是 vendor blog/教學/指引（omega、strangler、walking、ADR、Perslis）；「同向」只能作 design-shape，不能升格為本案已證明或把窗外來源算新證 |

---

## 7. 剩餘 UNVERIFIED（不得寫成 PASS）

1. **30–37%／≥20% 兩個數字**：來源在三個 ledger 與 14093 全文均未找到；UNVERIFIED（若主報告保留，需另附可直抓來源與樣本／分母；否則刪）。
2. **「外界無整包同形產品」**：未做完整市場／專利／私有部署掃描，UNVERIFIED negative。
3. **VNX 的 tamper-evidence**：hash chain 預設關閉、頁面自認非 tamper-proof；任何把 VNX 當 hash-chain ledger 背書的推論均不成立。
4. **agent-seatbelt 的獨立效能／覆蓋**：無 benchmark，phase 1 兩 adapters、live interactive Claude Code 未驗、OCSF-JSON 0 records；其「missing record fails run」是頁面自述，未由本 Lane 重跑。
5. **Nomos 的可用性／成熟度**：窗內無 GitHub release；repo created 2026-05；wrapped Linux profile 預設停用；LLM council 重現性與獨立效能未知。
6. **DeepSeek V4.1-Flash-1214 的無值守實跑與 OpenCode Go 路由細節**：官方承認模型、MIT、Windows 11 x64／WSL 不支援／鎖屏與 UAC 阻擋、DSH 同意預設；但沒有本機端到端測試；MarkTechPost 403；BizFlowAI 的 511GB/614GB VRAM、價格、第三方 leaderboard 未全部 primary 核實；OpenCode Go 的 Global 隱私設定與模型清單易變。
7. **Provenance PDF 的簽章真實性與獨立稽核**：作者自承 acquisition/signing 不公開、M4 authenticity 未建、目前 author-attested；且 2026-09 窗外。
8. **ADR 的 drift 實證與採用率**：BP-0150 是指引，無量化；BP-0085 等相關頁未作為 40 引文核實。
9. **Strangler／walking skeleton 的效果**：教學/概念頁，不是 agent 領域實證；walking skeleton 無日期。
10. **Omega 文章窗內有效性**：4/27、5/20 2026，早於 11/01；且四段門與本案三段接入非同一映射。
11. **14093 的生產外推**：單一獨立研究者 preprint、Boeing 10-K 樣本小、單 run、entity vertex 32.5% 泄漏；不能當 CAME/FTS5 已證明。
12. **Windows 無人值守三硬測（無人登入照跑、全鏈零 UAC、Orca 全關照跑）**：本次外部文件只證明困難與限制（UAC、lock screen、S4U 網路/加密限制、InteractiveToken 需登入、Codex MXC build/UAC setup、Claude sandbox 非邊界、OpenCode 無 OS sandbox 文件），沒有任一外部來源證明本案目標機已通過三硬測。
13. **SPFR 零權限的實作強制**：無外部文件直接驗證；需看實際 OS/憑證/服務帳戶設定，不能以架構描述代替。
14. **Codex hooks/subagents/skills 的成熟度標籤**：文件存在但本次頁面沒有逐功能 maturity 表；不可稱 Stable；Codex 最新為 alpha.32（其 stable 為 0.180.0）。OpenCode hooks 僅在 plugin docs 一句帶過，無完整 event/threat model。
15. **CEL 本身**：本次沒有官方 CEL 文件或版本；只有 OPA/Cedar 替代證據。不能把 OPA/Cedar 的實證直接轉成 CEL 的已證明。

---

## 8. 給 Main 的短建議（研究層，不施工）

- 把 40 §十五的「30–37%／≥20%」標為 **UNVERIFIED**，改用 14093/其他可讀來源的實際數據與正確分母；不要在報告中保留無來源百分比。
- 將 VNX 引用改成「確定性閘門＋每派工收據＋第二模型審查（hash chain 預設關閉，非 tamper-proof）」；將「tamper-evident」只留給真的 hash chain＋外部錨＋獨立 verifier 設計。
- 40 §十「宿主層最大未解」是對的；請把「全鏈零 UAC／無人值守」維持未證明，並把 Task Scheduler logonType、鎖屏、UAC 例外、S4U 網路限制列入宿主門硬測；不要把「不可按 UAC」寫成抽象風險而已，它是官方文件支持的硬限制。
- 給 PAVE／CAME 加上兩條外部反證對策：① 記憶不是 permission（argument-level 授權收據）；② 跨載體組合攻擊（memory/skill/MCP 聯合紅隊）。否則「兩攔截點＋元件級審查」仍可能被繞過。
- FTS5 不要寫成 embedding/vector；若一期只是詞彙召回，請正名；若要語意 recall，另列向量引擎與量測，不以 FTS5 冒充。
- 所有「外部同向」保留 THIRD_PARTY／設計形狀標籤；本案五件仍 **0/5 已證明**；不要把 408 或 formal verification 論文當成本案已運行證據。

---

*本 Lane G 交付完畢：唯讀查證，未施工，未改原件；僅新增本 Markdown 與 `web/WEB-LEDGER.json`。*
