# Lane B 報告：SWNF GENIE／GENIE MAKER／GENIE ARTIFICIAL 研究包 07–10 × PC 原件質疑式對照

日期：2026-12-28（亞洲／台北口徑）。
角色：GENIE-FINAL 研究唯讀子代理 Lane B；研究 only，未施工、未修改 PC 原件、未發布。
唯一寫入檔：本檔。

## 0. 範圍、方法與先說結論

- 研究包根：`C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\research\2026-12-27_五SESSION_SUNF-VNMCE整合研究包`
- 07–10 全部實讀：33 檔、439,977 bytes，逐檔全檔閱讀，不只看摘要。
- PC 原件新路徑（依 Owner 補充，本報告一律以此路徑為準）：
  `C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\SWNF_Workspace\GENIE MAKER_Workspace`
  共 28 檔、2,283,239 bytes；28 檔全部重算 SHA-256，其中 26 個唯一 hash，2 組逐位元重複（`01`、`02` 各一份在 research 根、一份在 CODEX 子夾）。附帶盤點到 5 個子資料夾，即含 5 夾共 33 個子項目。
- PC 三份 source 大檔：`GENIE MAKER x AES_討論-1.md`（481,456B／12,759 行）、`SWNF／GENIE MAKER_自舉開發_藍圖.md`（297,737B／2,011 行）、`SWNF／GENIE MAKER_討論.md`（763,615B／18,735 行），合計 1,542,808B／33,505 行。採「全檔標題與關鍵詞機器掃描＋人工精讀關鍵段」，未逐字通讀全部 154 萬 bytes 語料；抽樣與行號見 §2.2。
- 未執行 PC 原件內任何程式、未安裝外部工具、未連網重驗外部來源。所有外部版本／論文／網站數字皆只當「研究包所引證據」處理，不冒充本 lane 獨立查證。
- 本報告證據標記：
  - `[D]` 直接見於本次可讀 PC 28 檔（含 PC 研究衍生檔），附 `file:line` 或 hash。
  - `[P]` 只見於研究包／PC 研究檔對 Owner 或其他本地文件的轉述，底層原文（PI／PD／DOC-FF／vol／原始對話）不在本次可讀 28 檔中。
  - `[X]` 外部網路／第三方／廠商自述；未獨立重驗。
  - `[H]` 設計候選、架構假設或未實作承諾。
  - `[C]` 文件間衝突或待 Owner 裁決。

### 最重要五項發現

1. **07 的 PC 分母寫錯，且漏掉第三份 source 大檔。** 07 lane0 L4 寫 `source/ 僅2檔`，但新路徑 source 實際有 3 檔，漏掉 481,456B 的 `GENIE MAKER x AES_討論-1.md`；該檔 L82、L130–136、L565–603、L609、L842–848 反而最直接支持「AES 可承接大部分工程底座、MAKER 保留薄產品／編譯面」的路線。07 主報告 L5 的「32 項」也與實測 28 檔／33 子項目不符。
2. **MAKER 身分沒有收斂：07 明文「不是 OS」，10 卻記「Owner 更正：MAKER 是 OS 級 GENIE ARTIFICIAL」。** 07 L58、L109 與 01 A-03／A-08／I-01 一致排斥 MAKER OS；10 L49–51 改寫為「OS 級產品身分、OS 基礎設施複用 SWNF GENIE」。10 未引原始對話行號或時間戳，且用「不自建 kernel」調和，不能從字面上消除矛盾。
3. **`GENIE ARTIFICIAL`、六形狀、建造名牌／操作名牌、小頭像、偽多人格，在 PC 28 檔全部 0 命中。** 09、10 的「前身／延續」是概念對映，不是 PC 原詞；09 自己 lane1 L101／L115 又判「操作名牌無前身、全新缺口」，和主報告 L40「前身成立」互相矛盾。
4. **`CANDIDATE_ONLY`、`HANDED_OFF`、雙編譯面是研究層的整理命題，不是三份 source 的逐字定版。** 兩個英文詞在 source 三檔皆 0 命中；它們來自 01／02 對不在 28 檔中的 PI／PD／DOC-FF 轉述。PC 研究 03 自己提醒「引文可信度 100%、推論可信度約 70%」且 `NOT_PASSABLE_AS_IMPLEMENTATION_OR_RELEASE`。07 卻多處把研究綜合寫成「PC 原件定版」。
5. **分母與計分紀律倒退，且後檔直接違反前檔規則。** PC 覆用報告明文「任何百分比必須附分母，禁止單獨寫 65–75%」（`PC/research/.../00_README_交付索引.md` L43–52、`01_...總表.md` L322–330），07–10 仍大量使用無分母 90/60/35/65/75–85%、86/38 分與「只三張表、只三件自建」；07 L19 又寫「分數禁止跨輪比較漲跌」，10 L7 卻寫「可落地分由 82 升至 86」。此外 09 與 10 對 GSCF 是否推翻舊禁令相反、Hindsight 版本與閘門互相打架、繁中分詞 trigram 與 bigram 先後反轉、M4 在 07 被摺入 GENIE 單位契約但 10 又稱其是未解致命缺口。

---

## 1. 07–10 每檔覆蓋表（33 檔全部實讀）

以下「路徑」均相對於研究包根。`實讀` 一律為「全檔逐行」。核心只列該檔在其自身角色下的主張，不表示本 lane 接受其主張。

### 1.1 `07_SWNF-GENIE_GENIE-MAKER工程整合方案CKRS`（17 檔，204,509B）

| 路徑 | bytes | 實讀 | 核心 |
|---|---:|---|---|
| `07_.../CKRS_SWNF-GENIE_GENIE-MAKER_工程整合方案_2026-12-27.md` | 22,139 | 全 | 主方案：三層＋DO＋薄 MAKER＋雙編譯面＋CAME；階段、門檻、拒絕清單、主張分級 |
| `07_.../附錄_研究lane/附錄_lane0_PC唯讀盤點.md` | 4,082 | 全 | PC 盤點宣稱：Workspace 32 項、source 僅 2 檔、意圖總表定版、原生復用摘要 |
| `07_.../附錄_研究lane/附錄_lane1_Session抽取.md` | 19,864 | 全 | 三 chat（98e／8ea／4a7）時序抽取；Owner 原話要旨、衝突勝版、GENIE 定義晚間形成 |
| `07_.../附錄_研究lane/附錄_lane2_外部輪子查核.md` | 17,217 | 全 | 外部輪子用／借／不用：OpenSpec、Cedar、Hindsight、MCP、SLSA、Restate 等 |
| `07_.../附錄_研究lane/附錄_lane3_本地報告抽取.md` | 26,955 | 全 | 14 份本地報告＋GOAL 的定義、四件、五格、階段、門檻、不變量、工單條款 |
| `07_.../附錄_研究lane/附錄_laneA_意圖與eval輪子.md` | 10,080 | 全 | 意圖卡／回讀／假設鎖~75%；eval harness~85%、考題內容 0% |
| `07_.../附錄_研究lane/附錄_laneB_候選與授權輪子.md` | 12,605 | 全 | 候選信封~85%、GENIE.md 投影與 loss 檢查、外部 skill 授權准入 |
| `07_.../附錄_研究lane/附錄_laneC_組合與啟動輪子.md` | 13,175 | 全 | 雙編譯面串接~65%、啟動重建~80%/跨宿主55%、COMPOSE~85% |
| `07_.../CAME_正式規格_v0.1_2026-12-27.md` | 6,671 | 全 | CAME 候選技術規格：GBRAIN→CAME 命名、五層、bigram、選型、四階段 |
| `07_.../CKRS_CAME_Context-Atlas-Memory-Engine_工程評估規劃_2026-12-27.md` | 3,708 | 全 | CAME 可行性與五層覆蓋率：封存90／釘選60／圖冊35／分流65／邊界75–85 |
| `07_.../CKRS_CAME工程整合方案_原始意圖_SWNF-GENIE上位裁決_2026-12-27.md` | 26,467 | 全 | CAME 原始意圖、命題、五層施工、Hindsight v1.4.1、階段門檻與缺口 |
| `07_.../CKRS_反對立場_SWNDF主房記憶工程規劃反向鑑定_2026-12-27.md` | 5,005 | 全 | 反方大修：原子加工縮小、RAW-RAG 對照、懶分叉、量競爭、human-in-command |
| `07_.../CKRS_SUNF-VNMCE升級SWNDF主房記憶收斂版_突破口鑑定_2026-12-27.md` | 4,017 | 全 | 六件突破口：圖冊殘差、成本不等式、scope/generation、投影收據、三判定、蒸餾 |
| `07_.../CKRS_SWNDF-DB資料腦_應用於三層單一入口主房記憶_2026-12-27.md` | 5,965 | 全 | SWNDF 九條語意規則、原子 schema、圖片打包舊裁決、過重擱置 |
| `07_.../CKRS_SWNDF主房記憶_外界最新輪子交叉比對工程規劃_2026-12-27.md` | 5,769 | 全 | 外界輪子交叉比對；直接導入清單、四階段；此檔仍寫 trigram |
| `07_.../CKRS_MUSE合法黑箱行為學習_對映三層架構_SWNF-GENIE_2026-12-27.md` | 9,147 | 全 | 合法黑箱觀察 Muse 行為並對映 JIT 副房、記憶共享、DO、審批；明言學不到內部 |
| `07_.../CKRS_MAKER薄自建語意_外部輪子覆蓋率鑑定_2026-12-27.md` | 11,643 | 全 | 撤回「沒人替你做」；八項外界加權約七成、自寫接線約一成等估計 |

### 1.2 `08_MUSE-AGENT外界UIUX研究CKRS`（5 檔，98,597B）

| 路徑 | bytes | 實讀 | 核心 |
|---|---:|---|---|
| `08_.../CKRS_MUSE-AGENT外界UIUX體感優勢痛點技術工程_對SWNF-GENIE_GENIE-MAKER設計借鑑_2026-12-27.md` | 26,311 | 全 | 主報告：Muse UI/UX、優勢／痛點、技術分權、競品通則、A/B/C 借用清單 |
| `08_.../附錄_研究lane/附錄_lane1_UIUX用戶體感.md` | 22,129 | 全 | UI 形狀實測、主／副房、五分頁、核准卡、記憶、右欄、預設值 |
| `08_.../附錄_研究lane/附錄_lane2_優勢痛點.md` | 14,282 | 全 | 零設定、免費額度、任務強弱、隱私／未受命行動、預設值與最後一哩 |
| `08_.../附錄_研究lane/附錄_lane3_技術工程邏輯.md` | 18,485 | 全 | VM／狀態分離、兩安全域、tainted egress、記憶檔案＋DB 索引、Pods/Poppy |
| `08_.../附錄_研究lane/附錄_lane4_競品與UX通則.md` | 17,390 | 全 | 五大廠形狀收斂、入口、核准、記憶透明、主動性、activity history、MemCtrl |

### 1.3 `09_GENIE-ARTIFICIAL資料庫規劃CKRS`（5 檔，64,853B）

| 路徑 | bytes | 實讀 | 核心 |
|---|---:|---|---|
| `09_.../CKRS_GENIE-ARTIFICIAL_資料庫相關規劃深度研究交叉鑑定_2026-12-27.md` | 13,219 | 全 | 主報告：05→12 月演進、四 lane 對映、GSCF 衝突裁決、六缺口、入籍生命週期 |
| `09_.../附錄_研究lane/附錄_lane1_MAKER.md` | 15,551 | 全 | PC SWNF／GENIE MAKER 盤點、五模式、M1–M8、候選／驗收／入籍、操作名牌前身 |
| `09_.../附錄_研究lane/附錄_lane2_GENIE歷史.md` | 12,914 | 全 | 05 月 GENIE MAKER/LAMP/精靈階梯/完整 OS/Companion/總管歷史前身 |
| `09_.../附錄_研究lane/附錄_lane3_SWNF_VAGF.md` | 12,604 | 全 | VAGF/QSRF K0/K1/K2、Grant 五方交集、quarantine→qualification→promotion |
| `09_.../附錄_研究lane/附錄_lane4_SWOF前身.md` | 10,565 | 全 | SWOF/ASCE/STACK/PROFILE-TEAM/SKILLS-PLUGIN/LINE 大眾產品前身與排除項 |

### 1.4 `10_GENIE-ARTIFICIAL缺口補齊外界輪子CKRS`（6 檔，72,018B）

| 路徑 | bytes | 實讀 | 核心 |
|---|---:|---|---|
| `10_.../CKRS_GENIE-ARTIFICIAL缺口補齊_外界輪子工程鑑定規劃_2026-12-28.md` | 11,319 | 全 | 七缺口裁決、GSCF 參考 Muse Network、MAKER OS 級 Owner 更正、三期規劃 |
| `10_.../附錄_研究lane/附錄_laneA_入籍啟動接縫.md` | 14,751 | 全 | APM、Hermes quarantine、Cisco/SkillSpector、cosign、activation receipt YAML |
| `10_.../附錄_研究lane/附錄_laneB_PROFILE與操作名牌.md` | 12,899 | 全 | AGENTS.md/SKILL.md/Agent Plugins、Adea 版本生命週期、操作名牌綁定表 |
| `10_.../附錄_研究lane/附錄_laneC_小頭像記憶來源.md` | 10,058 | 全 | context manifest、Cited but Unused、MemCtrl、顯示／糾正路徑 |
| `10_.../附錄_研究lane/附錄_laneD_高風險邊界通則.md` | 14,063 | 全 | 高風險交易邊界 12 條草案、Cedar 三態、paper 前置；明言非定版 |
| `10_.../附錄_研究lane/附錄_laneE_MUSE網路與GSCF.md` | 8,928 | 全 | Muse Network 公開報導、GSCF route-out、分享規則、草稿五道與證據限制 |

---

## 2. PC 原件（新路徑）對照

### 2.1 28 檔盤點（現行路徑）

基準根：`C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\SWNF_Workspace\GENIE MAKER_Workspace\`
表內 `SHA256前16碼` 由本 lane 重算；相同前綴即相同完整 hash。3 份 source 另列完整 hash。

| 相對路徑 | bytes | SHA-256 前 16 碼 |
|---|---:|---|
| `research\01_GENIE_MAKER_意圖原意需求_總表.md` | 44,226 | `A40281193FBEAD72` |
| `research\02_GENIE_MAKER_研究報告.md` | 50,783 | `E3FEF8FC167F293E` |
| `research\GENIE MAKER 意圖／原意／需求總表 & 全域研究_CODEX鑑定報告\00_README_交付索引.md` | 6,610 | `965271DB80A3121C` |
| `...\CODEX鑑定報告\01_GENIE_MAKER_意圖原意需求_總表.md` | 44,226 | `A40281193FBEAD72`（重複） |
| `...\CODEX鑑定報告\02_GENIE_MAKER_研究報告.md` | 50,783 | `E3FEF8FC167F293E`（重複） |
| `...\CODEX鑑定報告\03_四項審查報告.md` | 20,945 | `253079C618BFF8EA` |
| `...\CODEX鑑定報告\04_需求覆蓋矩陣.csv` | 3,140 | `F741E7BA339A0527` |
| `...\CODEX鑑定報告\05_證據索引_全量帳本.md` | 105,460 | `B551461674C0C72D` |
| `...\CODEX鑑定報告\06_來源清單.csv` | 27,331 | `0DBDCAFA5FE8A5AD` |
| `research\GENIE MAKER_全域技術整合_v1.0\00_README_交付索引.md` | 5,940 | `6C1C2FE8C4FC20B7` |
| `...\全域技術整合_v1.0\01_GENIE_MAKER_全域產品技術功能能力域_總表.md` | 42,415 | `8F50C8CE638CBFFB` |
| `...\全域技術整合_v1.0\02_GENIE_MAKER_全域技術整合_研究報告.md` | 33,908 | `EFE5A12D83349D33` |
| `...\全域技術整合_v1.0\03_三項反向審查與能力覆蓋報告.md` | 13,290 | `2828ADFEFB2A5703` |
| `...\全域技術整合_v1.0\04_外部技術狀態矩陣.csv` | 14,139 | `244A57E4197B1DC8` |
| `...\全域技術整合_v1.0\05_證據索引_技術帳本.md` | 97,454 | `622FDA863F967B79` |
| `...\全域技術整合_v1.0\06_來源清單.csv` | 28,629 | `C7B205E843950A89` |
| `...\全域技術整合_v1.0\07_能力域對帳表.csv` | 5,170 | `CEBB4C757DC165A0` |
| `research\GENIE MAKER_原生能力復用與最小自建_v1.0\00_README_交付索引.md` | 5,934 | `E2F9B24DF49B1E82` |
| `...\原生能力復用與最小自建_v1.0\01_GENIE_MAKER_原生能力復用與最小自建_總表.md` | 29,615 | `7A06D14BE95AB616` |
| `...\原生能力復用與最小自建_v1.0\02_GENIE_MAKER_原生能力復用與最小自建_研究報告.md` | 25,066 | `F96F82EB330DBF48` |
| `...\原生能力復用與最小自建_v1.0\03_三項反向審查與自驗收報告.md` | 13,613 | `82557F0CBADC2D26` |
| `...\原生能力復用與最小自建_v1.0\04_責任復用矩陣.csv` | 8,953 | `F30B1CBB63B24F22` |
| `...\原生能力復用與最小自建_v1.0\05_證據索引_復用帳本.md` | 32,540 | `448BCB199F22D814` |
| `...\原生能力復用與最小自建_v1.0\06_來源清單.csv` | 27,981 | `C3F6C09F3E866568` |
| `...\原生能力復用與最小自建_v1.0\07_網路證據清單.csv` | 2,280 | `FC06EB1C5A27D4C4` |
| `source\GENIE MAKER x AES_討論-1.md` | 481,456 | `574E8B09C2720109...` |
| `source\SWNF／GENIE MAKER_自舉開發_藍圖.md` | 297,737 | `DF5D1B142B6FEB6F...` |
| `source\SWNF／GENIE MAKER_討論.md` | 763,615 | `00623ECBA1BD8FCB...` |

三份 source 完整 SHA-256：

- `574E8B09C272010939F7B36022AEDD2A44F7CBC518E5D2158EEA60AC3B81F808` — `GENIE MAKER x AES_討論-1.md`
- `DF5D1B142B6FEB6FA284EFA011826C9D799D2DC03DF73724433B50335103448D` — `SWNF／GENIE MAKER_自舉開發_藍圖.md`
- `00623ECBA1BD8FCBDDACB08863FE4171B7F2EACCDEE94F6CAE1B62F46D1D65DC` — `SWNF／GENIE MAKER_討論.md`

**盤點異常（相對 07 lane0）**

- 07 lane0 L4 寫 `source 僅2檔`；實際有 3 檔。第三檔 `GENIE MAKER x AES_討論-1.md` 檔內 L4–L6 顯示建立 2026-12-26、匯出 2026-12-27 00:18，大小 481,456B。這是 07「薄 MAKER／AES 已承接工程底座」最直接的原始比較報告之一，07 盤點分母漏列。
- 07 lane0 L3／07 主報告 L5 寫 `GENIE MAKER_Workspace（32項）`；現路徑實測為 28 檔＋5 子夾。若只算檔為 28，若算所有子項目則 33，皆非 32。這不是致命技術錯，但代表「檔數／項數」分母未定義。
- 07 L16 又稱 Workspace 與資料庫 `SWNF／GENIE MAKER` 逐檔同尺寸鏡像；資料庫鏡像不在本 lane 唯讀目標內，本報告不獨立確認鏡像關係，只確認本新路徑 28 檔內部有 2 組重複。

### 2.2 三份 source 大檔抽樣方法與實際定位

方法：先對整檔做 UTF-8 行號化與全量標題抽取（H1–H4；三檔分別 867／64／1,338 個標題，含重複的 Prompt/Response 與程式碼／表格標題）；再對 25 個以上詞組做全檔命中計數與前 N 個定位（如 `CANDIDATE_ONLY`、`HANDED_OFF`、`MAKER OS`、`一鍵`、`自驗收`、`Maker≠Checker`、`GENIE.md`、`GSCF`、`雙編譯`、`Thin`、`Activation`、`COMPOSE`、`BUILD`、`M1`、`Seed-0`、`RealUse`）；最後人工精讀下列段落，未把標題命中當全文讀過。

- `GENIE MAKER x AES_討論-1.md`（12,759 行）：精讀 L78–141（總裁決）、L213–250（使用者／定位）、L388–445（重疊與真值邊界）、L565–636（保留／停重複）、L774–848（最終裁決）；另以標題掃到 L1–4,846 之主要報告群。核心原文：L82「AES 已能承接…大部分 AI 工程建造基礎設施，但尚不能取代 GENIE MAKER 完整產品職責」；L130–136 分權；L565–603 停建重複／保留產品語意；L609「薄型、以語意產品為主的建造面」；L842–848 最終裁決 `ADOPT_AES_ENGINEERING_BASELINE / RETAIN_GENIE_PRODUCT_DOMAIN / NO_FULL_PRODUCT_REPLACEMENT_CLAIM`。
- `SWNF／GENIE MAKER_自舉開發_藍圖.md`（2,011 行）：精讀 L37–75（Authority Stack／D01–D13）、L95–121（R01–R20）、L194–290（責任架構／最小契約／生命週期／五模式）、L369–385（W00–W07）、L848–866（Gates）、L899–923（CR_OPEN）、L2007–2011（FAIL-CLOSED）。核心原文：L52–62 決策法位；L216「GENIE 不是第二個 OS」；L224 canonical NDJSON、GENIE.md 是投影；L279「MAKER 不能自己擁有 source admission、security veto、runtime、independent acceptance 或 release authority」；L283–287 五模式；L375「既有 Codex 作 bootstrap」；L2011「最終裁決仍為 FAIL-CLOSED」。
- `SWNF／GENIE MAKER_討論.md`（18,735 行）：以 H1–H2 全檔掃描定位 11 輪與各次修訂，精讀／抽讀 L10216–10275、L10417–10435（SWNF GENIE 命名與單一入口）、L13327–13480（COMPOSE/BUILD、首版 UX、自舉）、L14596–14879（MAKER 依賴與四模式）、L17101–17144、L18644–18710（Hermes-first、Host-neutral、最終路線）；並全会話檢索 `GSCF`、`GENIE.md`、`NOT_RUN` 等。關鍵限制：此檔自身是 Prompt/Response 彙編，不能把文內所有 Response 都當 Owner 原話。
- 25 份 research 衍生檔：全檔 hash、大小、標題盤點；對 01（277 行／全讀）、02（指定段 L152–264、337–427、658–746）、03（指定段 L104–164、220–250、281–335）做人工精讀；其他以標題／關鍵詞與指定段落核對。`04_需求覆蓋矩陣.csv`、`05_證據索引`、`06_來源清單` 與三個 README 主要用於核對分母、引用與交付狀態，未逐列全讀。

### 2.3 PC 原件 vs 07–10：一致／偏差／被 supersede／未見原件依據

| # | 07–10 主張 | PC 原件（現路徑，`PC/`） | 判定 |
|---:|---|---|---|
| 1 | GENIE MAKER 是意圖→候選件的編譯工廠，不是 GENIE 本體、不是 Agent／OS／runtime／marketplace／Checker／Acceptor（07 L15、L58） | `PC/research/01_...總表.md` A-01～A-03 L20–22、A-05～A-08 L24–27、I-01 L198、L257–261；`PC/research/02_...報告.md` L188–203、L213–226、L670–673 | **PC 研究層一致；原典原文未在 28 檔內。** 01 自述多引自 DOC-FF／PI／PD，必須標 `[P]`；07 將它寫成「PC 原件定版」略去轉述層。 |
| 2 | 最新 PC 原件已把 MAKER 定成「完整工廠」，薄四件是全圖第一刀（07 L15） | `PC/source/GENIE MAKER x AES_討論-1.md` L82、L130–136、L565–603、L609、L842–848；`PC/research/01` L198、L270；`PC/research/02` L409–415 | **部分一致、部分合成。** 12-26 AES 討論直接主張薄產品／工程底座分工；研究總表則把 COMPOSE 列為第一可交付，屬研究建議，不是 Owner 已接受。07 把「全圖」與「第一刀」強行串接，是合理設計敘事但非原文裁決。 |
| 3 | `CANDIDATE_ONLY`、`HANDED_OFF` 為 PC 原件定版候選狀態（07 L15、L58） | `PC/research/01` L24、L91、L134–137、L257–261；`PC/research/02` L183、L186、L217–226；三份 source 直接搜索皆 **0 命中** | **研究層有依據；source 無直接字面。** 01 L257 明說 V3 討論檔無 `CANDIDATE_ONLY`、DOC-11 身分斷裂；07 不應把跨版本研究分類壓成「原件單一定版」。 |
| 4 | PC 原意「用 GENIE 製作 GENIE」、非工程者、技能搬家、一鍵是 skills 轉換而非一鍵生產品、使用越好越強化（07 L25、L119） | `PC/research/02` L158–163；`PC/research/01` C-01～C-06 L62–68、B-01～B-10 L40–49；`PC/research/03` L106–110；三 source 對 Owner 早期句多為 0 直接命中 | **大方向一致，但原始 Owner 出處多不在 28 檔。** 02 明言「自舉飛輪」四字是助理命名（L159），且 V3 五模式是設計提案（L409–415）；07 引用時有保留，但「原典」字眼易被誤讀為可直接驗證。 |
| 5 | 07 把 M4 Activation Contract 收斂映射成 GENIE 單位契約，M3／M7 摺入 AES 帳本與效應帳（07 L62） | `PC/research/01` D-22 L103、J-11 L229；`PC/research/02` C-08 L695–698；`09 lane2` L44；`10 main` L11–16、L54 | **偏差。** PC 明說 installation reconstruction 無 owner；10 也把它列原致命缺口，另建 activation receipt 由治理面簽發。07 一頁映射把「Activation Contract→單位契約」等同，掩蓋 owner/schema 缺口，且未說 M3 content-addressed artifact store 落點。 |
| 6 | GENIE.md 不是 SSOT、手改只能成提案（07 L46、L58） | `PC/research/01` D-11 L92、F-14 L146；`PC/research/02` L238–249；`PC/source/...藍圖.md` L224、L279 | **一致。** PC 明確講 GENIE.md 是 human/LLM 投影，noncanonical；07 此點忠實。 |
| 7 | Maker≠Checker≠Acceptor；Owner 自驗收只能解釋成自動化驗證流程（07 L34） | `PC/research/01` B-13 L52、F-02～F-05 L134–137、L-02 L258；`PC/research/02` L255–261、C-06 L685–688；`PC/research/03` L140、L149 | **一致（文獻衝突存在）。** PC 明確認這是 Owner 要求與憲法正面衝突，調和原則是研究層建議；需 Owner 明示接受，非已實作。 |
| 8 | 雙編譯面 A/B 及 K-04 缺口；07 補串接契約（07 L59） | `PC/research/01` K-01～K-05 L243–247；`PC/research/02` C-14 L725–728、G-01 L738 | **一致＋新增設計。** PC 只發現 A/B 不同與缺口；07 的「同 candidate identity 貫穿、共用終態」是新的架構提案 `[H]`。 |
| 9 | 薄 MAKER 四件、五模式、M1–M8 8–15k LOC、六常數（07 L58–62、L119；09 lane1 L61–76） | `PC/source/...藍圖.md` L224、L238–246、L279–287、L375–385、L858–865；`PC/research/原生.../01_...總表.md` L264–326；`PC/research/01` D-13～D-19 L94–100 | **五模式／M1–M8 大致一致；四件是再切片，8–15k 是 EST 非承諾。** PC 技術整合報告明言 realization 全空（`00_README` L39–46）。 |
| 10 | SWNF GENIE＝fabric 治理面＋用戶唯一入口（07 L56） | `PC/source/...討論.md` L10216–10230、L10427–10431；`PC/research/01` A-10 L29；`PC/藍圖` L216、L279 | **一半一致、一半為後續 Owner 擴充。** PC 的 SWNF GENIE 是「人類主權語意世界的統一智能產品入口」；治理面本體不是 PC 原句。07 L51 已承認為 4a7 晚間 20:32–20:41 定版，屬 `[P]` 後續裁決，不是 PC 原文。 |
| 11 | GENIE ARTIFICIAL 是舊 GENIEArtifact 的收斂、六形狀、建造／操作名牌（09 主文 L9–40；10 L18–27、L49–51） | PC 28 檔像 `ARTIFICIAL`、`ARTIFICAL`、`建造名牌`、`操作名牌`、`小頭像`、`偽多人格`、`六形狀` **皆 0 命中**；有 GENIEArtifact／Companion／Profile Team 等前身概念，但無此命名的交付目錄 | **未找到 PC 原件依據（只找到概念前身）。** 09 主文自承「資料庫沒有 ARTIFICIAL 詞」；09 lane1 L101／L115 又說操作名牌無前身，與主文 L40 不一致。10 再在其上加 MAKER OS 級，證據鏈更遠。 |
| 12 | GSCF 舊禁令被今日團隊室取代（09 main L50–52；lane2 L44；lane3 L34） | `PC/source/...藍圖.md` L139、L1887（GSCF 是 W07+、另有獨立產品路由）；`PC/source/...討論.md` L1986（不建完整社群）；PC 28 無 `manager_social_ownership=FORBIDDEN` 原文 | **PC 支持「GSCF 是分離且延後」，不支持 09 的「收回第一層、取代禁令」。** 10 L46、laneE L21–31 反而回到 route-out；以時間論 10 應 supersede 09，且更貼近 PC。 |
| 13 | 166 驗收 NOT_RUN、系統已證明 18、可落地 82→86（07 L19／L119；10 L7） | PC 28 檔找不到「166 驗收」清單或「已證明18」分母；PC 自身承認實作 0、驗證近 0（`PC/research/CODEX.../03_四項審查報告.md` L224–232、L309–332） | **分母缺失／來源不可核。** 166/18 很可能來自 AES 專案其他帳本，不在本次 28 檔；不得當成本研究事實。 |
| 14 | 外部輪子版本、arXiv、星數、Muse 功能／訴訟／安全架構（07–10 大量） | PC 28 無對應原件；皆為研究包自引 URL／二手彙整 | **未在 PC 原件找到依據；本 lane 亦未連網獨立驗證。** 只能算 `[X]` 二手線索，不能算已驗事實。 |

### 2.4 PC 28 檔中可一票否決「07–10 當真」的原件警語

- `PC/research/.../03_四項審查報告.md` L104–110 自列五條已修正過度宣稱（一鍵、第一方 Artifact、Seed-0、可執行成品、單人即獨立驗收）；L114–116 說「引文可信度 100%、推論可信度約 70%」；L314–332 自判 `PASSABLE_AS_RESEARCH_DELIVERABLE / NOT_PASSABLE_AS_IMPLEMENTATION_OR_RELEASE`。07–10 的設計提案不得跳過這個法位。
- `PC/research/原生能力復用與最小自建_v1.0/00_README_交付索引.md` L43–52：三個覆蓋率分母不可混用，「任何百分比都必須附分母」。07–10 後續把大量單一百分比寫進主報告，沒有繼承這個紀律。
- `PC/research/原生.../02_...研究報告.md` L47、L252–254：機制存在率約 64.7%（八類等權）、責任達成率 49–53%（工作量加權）、生命週期 40–50%。07 把三者改寫為「約七成／剩下三成」，丟失分母。
- `PC/source/...藍圖.md` L2011：`最終裁決仍為 FAIL-CLOSED`；PC 文件的「MISSING／UNVERIFIED／CR_OPEN」不是可用成品。

---

## 3. 三個對象：原始意圖、設計意圖、需求、痛點、功能、定位、目標

> 以下把「PC 可見的早期原意」與「12-27 研究包後來定版／提案」分開。後者不得倒填成 2026-05～12-12 原件原話。

### 3.1 GENIE MAKER

- **原始意圖（PC 研究層，Owner 原話轉述）**
  - 「用 GENIE 製作 GENIE」：同一語意體系生產新 GENIE，不是再做外部工具鏈。`PC/research/02` L158；`PC/research/01` A-01 L20。
  - 面向「不會用智能體、只會用 LLM 的大眾」，降低工程門檻。`PC/research/02` L160；`PC/research/01` B-01 L40。
  - 使用越多越強化 MAKER 的 spec／插件能力，形成飛輪；但「自舉飛輪」四字是助理命名。`PC/research/02` L159。
  - 安裝後不是空殼；冷啟動能力＋一鍵把既有 Skills 轉為候選 Powers。`PC/research/02` L160；`PC/research/01` C-03～C-04 L64–65。
  - 長期願景含個人專業分身、第二大腦、多分身團隊聯動。`PC/research/02` L163；`PC/research/01` C-05～C-06 L66–67。
- **設計意圖**
  - 把 Owner 意圖＋已准入來源編譯成 **可攜、可重建、可審查、可交接的 GENIEArtifactCandidate**；聲稱上限 `CANDIDATE_ONLY`、`runtime UNBOUND`、成功終態 `HANDED_OFF`。`PC/research/01` A-05 L24、D-10 L91；`PC/research/02` L183–186、L217–226。
  - 只擁有 transformation truth，不擁有 world truth；不是 Checker、Independent Acceptor、Release。`PC/research/01` F-01 L133、F-02 L134、F-09 L141。
  - 對外保留單一 front door／低摩擦，內部拆成可驗 stage，禁止自我批准。`PC/research/01` A-04 L23、D-08 L89。
  - **原始/設計區別**：V3 的 Hermes-first、DSH-compatible、Seed-0、RealUse Dogfood、五模式，PC 02 L409–415 明列為助理提案 `DESIGN`，不是 Owner 原始明示；「一鍵生成產品」是後期飄移，不是原意（`PC/research/03` L106、L135）。
- **需求與痛點**
  - 痛點：被迫先學 framework／runtime／MCP／Skill manager／記憶引擎才有第一個價值；工具爆炸選擇過載；Skills 搬家難；越好用越難維護（狀態污染）；假完成；跨 session 失憶；產品不可攜；治理過重；雞生蛋。`PC/research/01` B-02～B-10 L41–49。
  - 需求：繁中自然語言單入口、非工程 Owner 不必 CLI 選 tool；意圖保真；來源／權利／版本可追溯；可重建；候選不得自驗；跨宿主語意等價；先有用成果（FUO）不是安裝／READY。`PC/research/01` G-01 L156、G-02 L157、G-11 L166、E-06 L118、H-06 L182、J-11 L229。
- **功能**
  - 主鏈：Intent → Readback → Assumption Lock／Source binding → Product truth／Graph → Plan／IR → Compile → Candidate → Same-input rebuild → Review → Handoff。`PC/research/01` L105、D-01～D-12 L82–93；`PC/research/02` L174–186。
  - 五模式：COMPOSE（不寫程式組合）、BUILD（真施工）、IMPORT（外部能力准入）、EXTRACT/FABRICIZE（source-first 抽取）、EVOLVE（RealUse 失敗回流）。`PC/source/...藍圖.md` L281–287；`PC/research/02` L360–372。
  - 治理功能：Readback、假設具名可撤回、來源准入、五元 truth refs 缺一 NACK、loss check、review、手改投影只成提案。`PC/research/01` D-02～D-12。
- **定位**
  - 產品／工程編譯工廠或 compiler plane；GENIE 產品家族成員；**不是** GENIE 本體、Agent、OS、runtime、marketplace、Checker／Independent Acceptor、Product Truth Owner、第十二個 Canonical Product。`PC/research/01` L10、A-03 L22、A-08 L27、A-10 L29；`PC/research/02` L196–203。
  - 2026-12-26 AES 比較檔再提案「薄型、以語意產品為主的建造面」，AES 承接工程底座，但保留 GENIE 產品域，不全量取代。`PC/source/GENIE MAKER x AES_討論-1.md` L609、L777–801、L842–848。這是後期設計建議，非 Owner 原意。
- **目標**
  - 可觀察、可解釋、可用的第一個成果；編譯忠實；可攜重建；獨立驗收；降低自建工程不是把成本轉成整合除錯；保留 LKG／rollback；有限自舉，不一次開放無限自我修改。`PC/research/01` E-06 L118、H-01～H-09 L177–185、I-12 L209；`PC/research/02` L386–397。

### 3.2 SWNF GENIE

- **PC 可見的原始／設計定位**
  - PC 12-09 討論把 **SWNF** 定義為 Semantic-World-Native Fabric／Sovereign Semantic World，把 **SWNF GENIE** 定義為「人類主權語意世界的統一智能產品入口」「統一人類工作及智能產品入口」；保留 OS-grade 能力但不再把整體架構叫 OS。`PC/source/...討論.md` L10216–10230、L10417–10431。
  - 人類只看到一個 GENIE、自然語言入口、不用選 Agent；GENIE 是工作區／產品身份，UI 只是投影。`PC/source/...藍圖.md` L222–224；`PC/research/01` A-10 L29。
  - 12-09 時 GSCF、社群、Mobile 等屬 W07+ 分離路線，不是第一層團隊真相。`PC/source/...藍圖.md` L139、L1887；`PC/source/...討論.md` L1986。
- **12-27 研究包擴充後的定義（屬後續裁決，不是 PC 原句）**
  - SWNF GENIE＝fabric 治理面＋用戶單一入口；治理所有 GENIE 單位的契約、通行證、效應帳、憲法攔截、實驗報告回流；用戶面唯一，LOOP 複雜度不外溢。`07` L56–57；`07 lane3` L19。
  - 04:47 晚間 Owner（研究包 lane1 抽取 L74–83）把 SWNF GENIE 與 E12 GENIE／MAKER 腳手架／B 凍結／A-C 飛輪綁成上位裁決。此段原話在本 lane 可讀範圍外，只能標 `[P]`。
- **原始需求、痛點、功能、目標**
  - 需求：非工程 Owner 用自然語言完成複雜任務；單人、單一控制面、Native E2E、自主閉環、無人值守；主／副房記憶共享、L3 只收記憶包；只收決策卡／成品。`07` L25–30、L50、L56–58；`07 lane1` L106–114。
  - 痛點：調度員負擔、LOOP 飄移、假完成、半套未接線、存在即驗收、裁決被推回、輪詢／彈窗、記憶不共享或污染、工具爆炸、成品不可攜。`07` L27。
  - 功能（後續定版）：唯一入口、意圖前台、治理所有單位、通過契約／通行證／效應帳／憲法攔截、把關決策卡、飛輪回流、Experiment 報告回 C。`07` L56–58；`07 lane1` L79–83。
  - 定位：不是新的平台本體，也不是外部專案集合；是既有三層身體上的治理面＋唯一入口；完整版靠飛輪逐件長出，不是一次建成。`07` L12、L56；`07 lane3` L19。
  - 目標：一個 Owner、一個入口、複雜度不外溢、低裁決但可審計、不假完成、自舉 SUNF-VNMCE。`07` L30、L33、L74–84。
- **必須保留的分歧**
  - PC 的 SWNF GENIE 是**產品入口／人類工作面**；07 把它加上**fabric 治理面**。兩者可以合成，但不是同一時期原文；任何施工票若說「PC 原典已定義治理面」都是 `[P]` 倒填。

### 3.3 GENIE ARTIFICIAL

- **名稱與證據邊界**
  - `GENIE ARTIFICIAL` 這個詞在 PC 28 檔 0 命中；PC 只有 GENIEArtifact／GENIE 產品家族／Companion／Profile Team／SKILLS_PLUGIN 等前身。09 自己也承認「資料庫沒有 ARTIFICIAL 這個詞」，並把它解釋為 GENIEArtifact（Candidate）的收斂命名。`09 main` L9；`09 lane1` L10。
  - 「六形狀」在 PC 28 檔亦 0 命中；PC 有七大 Primary Kinds、Canonical Taxonomy、SKILLS_PLUGIN 包、Profile/Profile Team、Stack 等分布，但沒有把六者定版成 ARTIFICIAL 交付目錄。`09 lane1` L80；`09 lane3` L19–20。
- **可追溯的原始意圖／前身**
  - 使用者要個人專業分身、第二大腦、多分身團隊聯動；GENIE 才是大眾產品、零門檻、LINE／IG 式介面；打造出的東西要能陪用戶執行日常工作。`PC/research/02` L163；`09 lane2` L24–26、L34–36；`09 lane4` L31–34。
  - 單一入口、完整 OS 狀態、安全可控／可治理／可回放、記憶公共池（2026-05-24 前身）。`09 lane2` L34–36。
  - 八月 Companion 的「身份≠呈現」與 OS Layer 的總管不持真相、SoD，是後來名牌／總管 UI 的工程前身。`09 lane2` L39–44。
- **12-27 設計意圖與需求（研究包合成）**
  - GENIE ARTIFICIAL＝總管依 Owner 意圖打造的產品；交付目錄 SKILLS／SKILLS-PLUGIN／STACK／PROFILE／PROFILE-TEAM／AGENT OS；建造名牌＋操作名牌＋預設 GENIE MAKER 師；單人格總管＋偽多人格名牌；操作名牌只在入籍後生成。`09 main` L3、L9、L27–44；`10 main` L18–27。
  - 痛點：非工程使用者不應操作 Agent/Skill/Profile/OS 細節；需要團隊體感但不能真的維護多個常駐人格；產品交付後要有可操作的陪跑角色；記憶來源不透明、刪不乾淨；高風險產品需邊界；候選／驗收／入籍容易假完成。`09 main` L11、L58–64；`10 main` L29–35；`08` L84–86。
- **功能**
  - 由總管發起建造名牌→MAKER 師讀回／假設鎖／雙編譯面→candidate→quarantine→manifest/digest/provenance→schema/oracle→qualification→獨立驗收→promotion→六形狀登記→生成操作名牌→RealUse 回流→EVOLVE。`09 main` L66–70。
  - 操作名牌綁定產品版本、digest、記憶範圍、權限引用、persona、lifecycle/successor；權限跟產品走、預設最小；不能持憑證、不能自驗。`10 laneB` L24–38、`10 main` L23–27。
  - 小頭像只宣稱「這次讀了此包」，不宣稱「依此回答」；以 manifest＋provenance＋範圍解析＋刪除 probe。`10 main` L29–33；`10 laneC` L7、L36–50。
  - 高風險產品：分析等級不掛執行工具；執行能力另立產品；授權包絡、硬上限、模型不持鑰匙、paper/shadow 前置；僅通則，數字待定。`10 main` L35–37；`10 laneD` L46–65。
- **定位**
  - GENIE ARTIFICIAL 是「被 SWNF GENIE 治理的產品／GENIEArtifact 家族」及用戶面名牌歸納；不是新 kernel、不是第二 authority root、不是真多代理人格。`09 main` L9、L50–52；`09 lane3` L32–34；`10 laneE` L23–27。
  - MAKER 是它的建造面／生產腳手架；10 另記 Owner 更正為「MAKER 本身是 OS 級 GENIE ARTIFICIAL，但 OS infra 複用 SWNF GENIE」。`10 main` L49–51。
- **目標**
  - 單人擁有多專家團隊體感、自然語言打造可治理產品、候選不能自驗、入籍與操作可追溯、限制高風險作用、先 SKILL 最小面再逐期擴展。`09 main` L11、L58–70；`10 main` L7、L53–58。
  - **最大風險**：這是一套對舊概念的後期重新命名與六形狀包裝，證據是概念對映而非直接原件；且 10 又把 MAKER 拉回 OS 級，可能重演 05 月「多產品綁一個 MVP／00 月全圖一次全開」的舊病（09 main L11、L70 自己警告）。

---

## 4. 重要選型與架構承諾（附證據等級）

| 承諾／選型 | 出處 | 本次可核狀態與等級 |
|---|---|---|
| 三層身體：L1 Hermes 常駐主房／L2 JIT 副房 omp 首選 Pi 備援／L3 Orca＋Codex+AES 工作房 | `07` L66–74；`07 lane1` L44、L59、L93–99 | Owner 起源＋晚間裁決經研究包轉述 `[P]`；非 PC 28 原句；未實機量測。 |
| SWNF GENIE＝fabric 治理面＋唯一入口 | `07` L56；`07 lane1` L78–83 | 12-27 後續 Owner 定義 `[P]`；PC 只有「統一產品入口」`[D]`；治理面是新增，不是 PC 原典。 |
| 薄 MAKER 四件：意圖卡／准入來源／候選信封（SBB）／交 AES 工單 | `07` L58–60；`07 lane3` L41–42 | PC 研究＋AES 討論支持方向 `[D]`，但四件是再切片 `[H]`；Owner 尚未接受；與 10 OS 級衝突 `[C]`。 |
| MAKER ≠ OS／Agent／runtime／驗收者、出現自有工單／帳本／完成判定即回收 AES | `07` L58、L109；`PC/research/01` A-03、A-08、I-01；`PC/research/02` L196–203 | PC 研究層強支持 `[D/P]`；最新 10 書記 Owner 更正 OS 級 `[C]`，未見原始對話。 |
| Maker≠Checker≠Acceptor；同模型多角只算 SAME_MODEL_BOUNDED_REVIEW | `07` L34；`PC/research/01` B-13、F-02、F-03、L-02；`PC/research/02` L255–261、C-06 | 原件確有衝突與 NORMATIVE 主張 `[D/P]`；07 調和是研究建議，無 Owner 簽署與實作。 |
| 候選狀態 CANDIDATE_ONLY／HANDED_OFF、Candidate≠Accepted≠Production | `07` L15、L58；`07 laneB` L23；`PC/research/01` A-05、D-10、F-04、K-01；`PC/research/02` L183–186、L217–226 | PC 研究轉述 `[P]`；三份 source 無字面 `[D-negative]`；V3 身分斷裂 `[C]`。 |
| 雙編譯面 A（意圖→Candidate）＋B（ProductTruth→Graph/Bundle/Projection），07 補 A→B 串接契約 | `07` L59；`PC/research/01` K-01～K-05；`PC/research/02` C-14、G-01 | 原件有兩個被先後叫 MAKER 的編譯面與 K-04 缺口 `[D/P]`；「同一 candidate identity 貫穿」是新設計 `[H]`，未有契約文本或實作。 |
| GENIE.md 非 SSOT、手改只成提案；canonical 用 NDJSON | `07` L46；`PC/research/01` D-11、F-14；`PC/research/02` L238–249；`PC/藍圖` L224、L279 | 直接 PC 研究＋藍圖支持 `[D/P]`；是本輪最穩的邊界。 |
| M1–M8 最小薄 core（Semantic Core／Compiler Orchestrator／Ledger／Activation／Policy／Adapters／Evidence／UX） | `07` L62；`09 lane1` L61–76；`PC/research/原生.../01` L264–326 | 研究和估算存在 `[D/H]`；8–15k LOC 是 EST；07 將 M4 摺入單位契約、把 M3/M7 併 AES 是未證映射。 |
| CAME 五層：封存 SQLite+FTS5／釘選六態＋support set／圖冊 manifest／懶分叉／邊界 Cedar 雙 PEP＋human-in-command | `07 CAME 規格` L31–50；`07 CAME 整合` L99–115；`07 主報告` L77–85 | 完全研究設計 `[H]`；外部零件來源是 `[X]`；無實作、無基準、已證明 0。 |
| 繁中分詞先驗：bigram 為預設候選，20 題驗，未過不進階段 2 | `07 CAME 規格` L36；`07 CAME 整合` L103、L134 | 設計＋單篇教學引用 `[H/X]`；同包早先版本的 trigram 已被後檔反轉 `[C]`。 |
| 外部輪子：Cedar PDP、Hindsight 投影、SQLite/FTS5、MCP、SLSA/cosign、Inspect AI、APM、Gateway | `07` L91–94；`07 lane2`；`10 laneA`；`10 main` L11–27 | 皆未本機試跑；版本與安全預設多為二手網頁 `[X/H]`；Hindsight 版本／閘門自相矛盾 `[C]`。 |
| GSCF 社交層：先兩兩連接、每連接獨立規則／reviewer／草稿五道、真社交與名牌分區 | `10 main` L44–48；`10 laneE` L23–31 | 10 稱 Owner 更正參考 Muse Network，但無原始對話與 Muse 一手審計 `[P/X]`；屬日後待辦，不進當前分期。 |
| 啟動接縫：APM lockfile＋Hermes quarantine＋雙掃＋cosign＋activation receipt（SWNF GENIE 治理面簽發） | `10 main` L11–16；`10 laneA` L54–88 | PC gap 為真 `[D]`；receipt schema 是草案 `[H]`；APM/掃描/cosign 未安裝實測 `[X/H]`。 |
| MAKER OS 級 GENIE ARTIFICIAL，OS infra 複用 SWNF GENIE、不持第二權威根 | `10 main` L49–51 | 只有 10 敘述轉述 Owner 更正 `[P]`；與 07／PC 研究衝突 `[C]`；原文時間戳、範圍、與薄契約關係皆待裁決。 |
| 零裁決→低裁決：定版期接受一頁門檻一次，未涵蓋＝拒絕＋記帳＋週報；h-in-command | `07` L33、L85；`07 lane3` L72–80 | Owner 原意＋審查調和 `[P/H]`；「零裁決」與「低裁決／人審」是實質修正，需要 Owner 明示接受；無運行數據。 |
| 166 驗收 NOT_RUN、系統已證明 18、可落地 86 | `07` L19、L119；`10` L7 | 未在 PC 28 找到分母與帳本，`[INSUFFICIENT]`；不得當工程承諾。 |

---

## 5. 矛盾、過度宣稱、缺失分母、未授權施工風險

### 5.1 明確矛盾與待裁決點

1. **MAKER 是薄編譯腳手架，還是 OS 級 ARTIFICIAL？**
   - 07 L58：「明文不是 OS／Agent／runtime／驗收者／日常入口／第二控制平面／完整工廠」；07 L109 拒絕「MAKER OS／Agent 化」；PC 01 A-03／A-08／I-01、02 L196–203 也是 bounded compiler，OS 是 legacy。
   - 10 L49–51：Owner 更正「MAKER 本身是 OS 級 GENIE ARTIFICIAL」，又說「不自建 kernel、不持第二權威根」。
   - 判定：語義上可硬拆成「MAKER 作為 OS 級產品形狀（ARTIFICIAL）」與「MAKER 作為薄編譯 contract plane」兩個不同實體，但 10 沒有給新 identity／owner／claim ceiling，兩者仍共用 MAKER 一詞。**這是整個 07–10 最大未決 conflict。**

2. **GSCF 是收回總管第一層，還是 route-out 獨立社交層？**
   - 09 main L51：今日收回第一層與 08-28 social ownership 禁令「正面相左」；裁決以新裁決取代舊條。
   - 10 main L46、laneE L21–23：Muse Network 形狀證明舊禁令**不必推翻**；主代理不直接社交；GSCF 是獨立社交層，總管不持社交真相。
   - PC 藍圖 L139／L1887 更接近後者（GSCF 是 W07+ 另產品）。
   - 判定：若 09 所謂團隊室只是偽多人格 UI、不含真社交真相，則 09 的「取代禁令」是錯述，10 是修正；若 09 真的要總管持社交真相，10 推翻它。兩者不能並存，應作 supersession 記錄。

3. **自驗收 vs Maker≠Checker 的和解尚非 Owner 裁決。**
   - Owner 原話要 AI「自驗收、自交付」（PC 02 L408／01 B-13）；同一份研究又指這是與憲法正面衝突（PC 02 L685–688、01 L-02 L258）。
   - 07 L34 把它寫成「定版：AI 執行驗證，acceptance 簽署歸 Owner／獨立 checker」。這是研究建議的正確方向，但沒有 Owner 簽字、也沒有獨立 checker 人選／機制；在單人場景下不能稱為已解決。

4. **M4 Activation 的歸屬自相矛盾。**
   - 07 L62 把 PC M4 Activation Contract 收斂成「GENIE 單位契約」；07 L119 又承認安裝期重建無 owner。
   - PC 01 D-22／J-11 說它是 GAP；10 L11–16、laneA L54 又說它是原致命缺口，需另定 activation receipt，owner 是 SWNF GENIE 治理面。
   - 判定：07 的映射是未證簡化；單位契約與 activation/qualification receipt 是不同物件、不同 owner、不同狀態機，不能合寫。

5. **分詞方案前後矛盾。**
   - `07 SWNDF 外界輪子` L30：「中文分詞（trigram）列 20 題驗」。
   - `07 CAME 整合` L103：「trigram 二字詞全盲，定版 bigram＋首字 token」；`CAME 規格` L36 也採 bigram。
   - 判定：後檔應 supersede 前檔，但早期報告未標已被覆寫；施工票若引用 L30 會選錯 tokenizer。

6. **Hindsight 版本與接入狀態前後不一致。**
   - `07 主報告` L91、`07 lane2` L81／L85／L115：只查到 v1.3.2（2026-12-10），v1.4.1 未核；先試跑。
   - `07 CAME 整合` L119／L144：稱 v1.4.1 12-22，且「前輪 v1.4.1 未核缺口本輪關閉」，並列入 `VERIFIED`；`07 SWNDF-DB` L31／L41 與 `07 SWNDF 外界比較` L27、`10 laneC` L30 直接寫 v1.4.1；但主報告 L91／L119 與 lane2 L85／L115 仍稱只查到 v1.3.2、v1.4.1 未核。
   - 判定：同一包內存在 v1.3.2／v1.4.1、直接可用／試跑過閘兩套狀態，卻沒有可信 release 附件或已執行紀錄；版本鎖定前不可依賴。Hindsight 的預設認證／安全旗標也只在二手來源。

7. **09 自己對操作名牌前身互斥。**
   - 09 main L40：「前身成立；名牌人物化今晚新增」；09 lane2 L24／L60 同。
   - 09 lane1 L101／L115：「操作名牌無、缺口、全新概念，資料庫無前身」。
   - 判定：若以 GENIE LAMP「分身智能體直接執行日常工作」為前身，是概念類比，不是正式操作名牌載體；不能同時寫「已具備」與「缺口」。

8. **計分規則自打嘴巴。**
   - 07 L19、CAME 整合 L22：「分數禁止跨輪比較漲跌」。
   - 10 L7：「可落地分由 82 升至 86」。
   - 判定：直接違反自身規則；除非 10 明示是同輪修訂（但仍需改寫「跨輪」定義），否則 86 不具可比性。

9. **08 的能力排名處理不一致。**
   - 08 main L17 把「9.3 居首」放在最重要的白話裁決，說日常能力強；L97 又把它降為 `INSUFFICIENT（作排名）`，理由是單人 9 項、美國情境。
   - 判定：可以在敘事中提及，但不得在願景層使用「居首」作設計正當性；應改成「單一評測者的小樣本觀察」。

### 5.2 過度宣稱與證據等級膨脹

- **把研究綜合寫成「PC 原件定版」**：07 L15、L58、L62 將 `CANDIDATE_ONLY`、雙編譯面、M1–M8 映射等源於 01／02 的第二層研究判斷寫成原件定版；PC 03 自己已說 `NOT_PASSABLE_AS_IMPLEMENTATION_OR_RELEASE`。
- **把設計分／覆蓋率當接近事實**：CAME 五層 90／60／35／65／75–85%、MAKER 八項 75／85／50／40% 等，雖在小字寫「估計」，主文和摘要卻大量以「輪子已齊」「只三件／三張表」「只差接線」呈現；PC 00_README 要求任何百分比都附分母。沒有分母的 90% 不等於可施工 90%。
- **`VERIFIED` 標籤過度**：07 lane2／laneA／laneB／laneC 把版本、授權、命令形狀多源部落格互相引用標 `VERIFIED`；08 main L98 在官方安全文直開 403、只靠三家二手轉述下仍標 `VERIFIED（形狀）`。這不是 primary-source verified，應降為 `multi-secondary corroborated`。
- **外部產品／競品分數當全場事實**：07 CAME 整合 L126–128 寫「真相治理 90 vs 約70、可稽核 88 vs 約55…全場空白軸」；這些是無 rubric 的主觀設計分，不是量測；「範式突破」更是自認「採用驗證零」。08 main 的 86／38、09 的 88／90／82 同樣沒有計算式。
- **「三張表＋接線」低估整合量**：10 main L7／L55 把七缺口壓成 activation receipt、名牌綁定表、詞彙表；但 receipt 要做 quarantine、包狀態、scope、scan、sandbox、signature、residual surface，且 APM/Cosmos/Hermes 都未真實裝測。這只是待驗工作量，不是已收斂事實。
- **「Muse 分權＝我們可借」過度延伸**：08 lane3 自承官方安全文 403、部分架構乃逆向量測／二手彙整，且 lane4 自承競品文「讀文件未實測」。可借形狀，但不能把 Muse 當品質 benchmark 或已被本系統實證採納。
- **「GENIE ARTIFICIAL 是舊物收斂」不是詞源事實**：09 承認 PC 無此詞；可以說「概念對映」，不能說「原本已存在 ARTIFICIAL 六形狀／操作名牌」。

### 5.3 缺失分母（可導致假完成）

| 缺失分母 | 具體位置 | 風險 |
|---|---|---|
| PC 檔數／項數 | 07 lane0 L3–L4（32 項、source 2 檔）vs 實測 28 檔＋5 夾＝33 子項、source 3 檔 | 漏掉 481,456B AES 關鍵 source；覆蓋率分母錯 |
| 五層覆蓋率 | 07 CAME 規格 L33–46、CAME 評估 L7、CAME 整合 L22 | 90／60／35% 是子功能「覆蓋」還是可用度／風險？未定義，不能進工程帳本 |
| MAKER 七成／三分之二／只一成 | `07 MAKER 薄` L8–12 | PC 原生報告明確禁寫單一 65–75%；07 再以「約七成」概括三種不同分母 |
| 166 驗收／18 已證明 | 07 L19、L119；10 L7 | 沒有清單、條目 ID、fail/pass 基準；不能宣稱已證明或升格依據 |
| 設計總分 | 07 L19／CAME L22；08 L19–31；09 L11；10 L7 | 評分器、權重、評審、盲測皆未明；82→86 又違反禁止跨輪比較 |
| 「只三件／三張表」 | 07 L17、MAKER 薄 L10–12；10 L55 | 未計 eval oracle、20 題、rights 政策、SBB 例證、封裝／回滾／授權／觀測／跨宿主 |
| 「五模式／六形狀」完整度 | 07 L60；09 L66–70 | 把願景分類當已完成分類；0 程式、0 測試 |
| 外部輪子覆蓋率 | 07 laneA/B/C 各表；10 七缺口 | 分母是「子功能清單比例」自認非量測；不同 lane 不同分母不可加總 |
| 事實分母 | 08 對 Muse 9.3、下載／額度／價格等 | 來源層級 B/C、樣本單一／新市場；不可轉成設計門檻 |

### 5.4 未授權施工與治理風險

1. **薄 MAKER 先落地時，若越過 AES P0／政策包 gate，會重演假完成。** 07 將 166 NOT_RUN／AES P0 結案列前置，但沒有可讀帳本；07 又給「A 提前骨架」可先做 10 件候選，實務上極易被解讀成先寫 code 再補 gate。需要把「研究／編制」和「施工」用獨立目錄、唯讀輸出、核可票硬隔離。
2. **雙帳本＋多控制面風險。** CAME manifest、效應帳、AES 帳本、artifact ledger、activation receipt、GSCF 審核都在各自文件有寫入提議。07 L62 把 M3／M7 摺入 AES 帳本，但沒有指定誰是唯一 writer、誰持有 candidate store／receipt store。三個都自稱「只認帳本」時，極易出現第二個 authority root，正是 PC VAGF 明文禁止。
3. **MAKER OS 稱號造成 scope blow-up。** 10 把 MAKER 定成 OS 級 ARTIFICIAL，雖說 infra 複用 SWNF GENIE；歷史上 2026-08-27 OS 升格提案正因 authority creep 被 V1 駁回（02 L188–203）。未先定 identity/claim ceiling 就依 OS 級名稱開工，會把薄腳手架變回完整平台，重演原案 42 分拒絕。
4. **Maker≠Checker 在單人場景的獨立性造假風險。** 若同模型多角被寫成 independent，或 AI「自驗收」被誤讀成自簽 acceptance，將直接破壞假完成防線。10 自己仍把「Maker≠Checker」寫進 receipt，但沒有指定誰簽、不同 OS principal／程序隔離如何證明。
5. **候選／入籍狀態未由程式強制。** 10 的 activation receipt 只是 YAML 草案；如果施工時先做操作名牌、後補 quarantine／scan／sandbox，名牌會先對外可見，產生「未驗收入籍」的假可用。必須以「無 active receipt 不得生成操作名牌」為硬斷言。
6. **GSCF 真社交與偽人格混線。** 09 與 10 對此相反；若依 09 把社交真相放總管第一層，會與舊 social ownership 及隱私邊界衝突；應先以 10 的 route-out 為預設，GSCF 日後另案。
7. **高風險交易條款不是授權。** 10 laneD 的 12 條僅草案、Owner 只說量化為例；若 MAKER 直接把它當規格，會提前把交易執行、限額、paper 期限等未定數字寫死，違背「屆時設計」。
8. **外部工具未試跑就接入的供應鏈／認證風險。** Hindsight 預設無認證、APM/Cosmos/SkillSpector/Cisco 掃描未安裝實測、Muse Network 只有二手報導；不能把「用／借」清單當已安裝授權。這也違反 07 自己「零程式、已證明 0」的謹慎。
9. **將外部未證版本當安全修補。** Hindsight v1.4.1 的 v1.3.2/v1.4.1 分歧、Cedar/OPA/Cosign 等版本錨若無官方附件與 hash，不應寫進施工票的「已釘版」欄。

---

## 6. 8–12 條待進入逐主張帳本的主張與反證問題

以下每條應建 `claim_id / exact text / evidence tier / denominator / falsifier / owner / status`，在未過前不得升格為施工依據。

| ID | 待入帳主張（出處） | 目前等級 | 反證／必答問題 |
|---|---|---|---|
| B-01 | MAKER 是薄意圖編譯腳手架，不是 OS；出現自有工單／帳本／完成判定即回收 AES（07 L58、L109） | `[D/P]`，與 10 `[C]` | 10 L51 的「Owner 更正 MAKER 是 OS 級 ARTIFICIAL」原文、時間、範圍為何？若成立，07 哪些句子 superseded？若不成立，10 為何列入 Owner 更正？ |
| B-02 | PC 原件已把 `CANDIDATE_ONLY`／`HANDED_OFF` 定為候選終態（07 L15、L58） | `[P]`，source 無字面 | 三 source 0 命中；僅 01/02 引 DIFF 外文件。請列可取得原文件行號與 V0/V1/V2/V3 版本範圍；V3 的 L-01 身分斷裂如何處理？ |
| B-03 | M1–M8 可收斂進三層，M4→GENIE 單位契約，M3/M7→AES 帳本與效應帳（07 L62） | `[H]`，PC gap `[D]` | PC 01 D-22/J-11 與 10 gap1 都說 activation 無 owner/schema。請畫出 candidate store、receipt store、effect ledger 的唯一 writer；若仍分離，怎能說 M4 已收斂？ |
| B-04 | AES 已承接約三分之二工程難點、外部再覆蓋約七成、自寫僅約一成／只三張表（07 MAKER 薄 L8–12、10 L55） | `[H]`，分母缺失 | 三分之二的分母是 43 Capabilities、20 R 需求、工期、測試還是人日？請依 PC 三分母重算（機制 64.7%／責任 49–53%／生命週期 40–50%），並把 eval、rights、SBB、回滾、跨宿主成本列入分母。 |
| B-05 | 設計分可比較且可落地分由 82 升至 86（10 L7）；07 L19 又禁止跨輪比較 | `[H/C]` | 請提供評分 rubric、權重、評審與固定分母；86 是否回收？若不回收，07「禁止跨輪」要改寫還是限定同輪？ |
| B-06 | 自驗收衝突已調和為 AI 全流程驗證、acceptance 歸 Owner／獨立 checker（07 L34） | `[P/H]` | 單人 Owner 下獨立 checker 是誰／如何隔離？同模型多角是否只算 SAME_MODEL_BOUNDED_REVIEW？Owner 是否已明示接受此調和，而非研究員代為定版？ |
| B-07 | GSCF 應 route-out 獨立社交層，不須推翻舊 social ownership 禁令；主代理不持社交真相（10 L46、laneE L21–31） | `[P/X]`，09 反向 `[C]` | 09 L51 的「今日收回第一層、取代禁令」來源在哪？若 10 是後續 Owner 更正，請補時間戳與取代記錄；Muse Network 細節只有二手報導，不能作安全事實。 |
| B-08 | GENIE ARTIFICIAL 是 PC 舊 GENIEArtifact 的收斂；六形狀、建造／操作名牌有前身（09 main L9–40） | `[H]`，PC 0 命中 | 28 檔無 ARTIFICIAL／名牌／六形狀；09 lane1 又稱操作名牌無前身。請把「概念前身」與「交付載體」分欄，不能寫「已具備」。 |
| B-09 | 外部輪子已齊：Hindsight v1.4.1（或 v1.3.2）作為記憶投影、Cedar v4.16、APM 1.0.2、cosign/SLSA、雙掃、Muse 安全形狀；只差組裝（07 L91–94；10 L11–27） | `[X/H/C]` | 哪一份官方 release／附件可核？v1.3.2/v1.4.1 哪個為真？預設認證、Memory Defense、簽章驗證、scanner recall 皆未本機測試；提供可重跑清單與失敗 fallback。 |
| B-10 | CAME 五層＋bigram＋20 題對照臂可建立真相治理記憶；圖冊殘差為範式候選（07 CAME 整合 L128、L134；CAME 規格 L33–58） | `[H/X]` | 0 程式、0 實跑；五層 90/60/35/65/75–85% 分母不明；trigram→bigram 要 supersede 誰？「殘差與錯誤相關」如何證偽、失敗降回什麼？ |
| B-11 | Muse 的 UI 形狀、核准模型、tainted egress、記憶可見性可直接借；能力 9.3 居首（08 main L17、L37–85、L107–164） | `[X]`，部分 `[H]` | 官方安全文 403、多數競品文自承未實測；9.3 是單人 9 項美國樣本，08 L97 自己降 INSUFFICIENT。請列哪些是 B/A 實測可支撐的「形狀」，哪些只能當設計靈感，不做排名。 |
| B-12 | 零裁決／低裁決＋碰觸≤2＋166 驗收 NOT_RUN、系統已證明18，皆可作門檻（07 L19、L33、L85） | `[P/H/INSUFFICIENT]` | 166 與18 的清單、分母、計算者、證據在哪？無帳本時如何證明碰觸中位數≤1、誤擋≤5%、假完成0？請先建立可重跑 20 題與 baseline，否則門檻只是口號。 |

---

## 7. 覆蓋與讀取限制

1. **07–10 全覆蓋，但不是事實全驗證。** 33 檔、439,977B 全部實讀；但其中大量外部 URL、版本號、arXiv、競品數據、Muse 使用報告、法律事件未連網、未開原始網站、未跑外部程式，故只能當研究包主張 `[X]`，不能當本 lane 獨立證明。
2. **PC 28 檔不是歷史原典全集。** 本路徑只有 3 份 source 與 25 份研究衍生／帳本（含重複）；許多 01／02／09 引用的 PI-PKG、PD-PKG、DOC-FF-00～19、SWOF vol-01～40、VAGF／QSRF 藍圖、SWNDF r2、資料庫鏡像皆不在本 lane 可讀 28 檔內。故對那些條文只可說「PC 研究檔如此轉述」，不能說「已直接核對原典」。
3. **三份 source 未逐字讀完。** 33,505 行、1.54MB 文本以全檔標題／關鍵詞掃描＋指定段精讀；未覆蓋每個 Response 的全部段落，也無法判定文內哪些段落是 Owner 原話、哪些是模型生成（文檔本身是 Prompt/Response 彙編，只有 `## Prompt` 段可較可靠區分）。因此「Owner 原意」的強度受限。
4. **25 份 research 的抽樣不完全對稱。** 01 全讀（277 行）；02／03 只讀指定衝突／審查段，其餘為標題與關鍵詞；technical/reuse 兩包只讀關鍵段與目錄；id 矩陣／來源清單未逐列。故不能保證未發現所有隱藏反例，特別是 CSV 矩陣面。
5. **Owner 原始 12-27 四個更正、4a7 chat、GSCF Owner 最新更正、MAKER OS 級更正** 在本 lane 可讀範圍只是 07／10 的轉述，未直接讀原始聊天全文；若要入正式帳本，需由有權限的主代理回補原始訊息行號、時間與截圖／hash。
6. **未修改任何原件。** 本 lane 只讀取；未寫入 PC、研究包 07–10、憑證、索引或附錄；唯一新增本檔。
7. **檔案盤點時間點**：以本次讀取時的新路徑狀態為準（28 檔、2,283,239B、26 unique hash）。若後續 Owner 再新增／移檔，所有計數與 hash 需重算。

---

## 附：本 lane 的建議下一步（研究 only，不施工）

1. 請 Owner 先裁決 **B-01（MAKER 是薄 compiler 還是 OS 級 ARTIFICIAL）** 與 **B-07（GSCF）**，以明文 supersede 舊句；未裁決前不得開 MAKER OS 級或總管社群功能。
2. 要求 07 盤點補回第三份 source `GENIE MAKER x AES_討論-1.md`，重算 PC 分母與 28 檔／33 子項；所有引用 `CANDIDATE_ONLY/HANDED_OFF` 處改標「研究綜合」或補原始文件行號。
3. 以 PC 三分母規範重做 CAME／MAKER／ARTIFICIAL 覆蓋表；收回無分母 `82→86` 及任何跨輪比較分。
4. 將 activation receipt、CAME manifest、效應帳、AES 帳本、GSCF 草稿分開列「唯一 writer／owner／狀態機／最低證據」，先解決 B-03，不要把 M4 硬摺進單位契約。
5. 任何施工授權前，先關閉 Hindsight 版本與安全預設、trigram/bigram、外部輪子是否本機試跑這三類可一票堵死的證據問題。
