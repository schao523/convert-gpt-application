# DUAL-CP E4｜整合增量 Plugin Design Specification
**酷 Vibe 動畫故事導演 (Vibe StorySpirit Director)**  
E4 v0.2 DRAFT — Knowledge Binding Enhancement | 2026-12-30 | v1.0.6 → v1.0.7 candidate  
本修訂由 Owner 指示進行，非對完成後版本的最終內容/散布批准；保留 E4 v0.1 和核准 E1–E3 原件。本修訂不改既有功能、流程關卡、資料模型、品質門檻或執行授權。待 Owner 核准；不是已實作／已通過產品測試／canonical handoff。

## 1. Identity
Plugin identity: gpt-37ecb98690a080478ad351d953cdf07e；Publisher/Developer Shen-Chang Chao。維持名稱、核心定位和相容意圖。基準 cool-storyspirit-director_v1.0.6_desktop(1).zip SHA-256 76a769e04603e7af18d401f5b897faa55e2f2c51846184bd46d1ef06b4e7a76b。125 files；兩份版本 manifest 為 1.0.6；122 個 CONTENT-MANIFEST 成員的 size/hash 一致；8 Skills、48 Skill references；本輪只讀。文件清冊見 E4 baseline inventory。候選 1.0.7 尚未 build，版號為 E1 已核准的候選目標。

## 2. Approved Design Statement and source authority
Owner 原始需求（不改義）：

| 編號 | 需求 |
|---|---|
| R01 | **共用表演入口。** 擴充現有角色表演流程，讓使用者選擇單人或雙人。既有單人專案可直接開啟並依原流程完成。 |
| R02 | **雙人輪流對話。** 每句台詞須指定說話者及起訖時間。可分別設定兩人的聲音、語氣與表情，以及聆聽者的眼神、表情或動作。第一版以輪流發言為範圍。 |
| R03 | **口型同步。** 可見說話者的口型須與台詞同步。雙人同框時，須能區分說話者與聆聽者，並以實際樣片驗證兩人能輪流發言。 |
| R04 | **選用 CP-03。** 單人與雙人流程都可在表演素材就緒後進入 CP-03，也可直接輸出純人物影片。CP-03 另可匯入既有的單人或雙人表演影片。 |
| R05 | **畫面編排。** CP-03 支援插入經文投影片、插圖與照片，可全螢幕呈現或與人物組成子母畫面。使用者可確認或調整插入點、持續時間與切回人物的時間。 |
| R06 | **共用時間軸。** CP-03 以已確認的對白與表演時間軸為準。切換畫面時原聲持續播放，切回人物或顯示子母畫面時，使用同一時間點的表演畫面。 |

原最低驗收：
- **既有單人流程**可直接完成純人物影片。
- **單人＋CP-03**可從人物切到經文投影片再切回，原聲連續，換頁對準講解內容。
- **雙人＋CP-03**可完成同框輪流對話、切入插圖或子母畫面、再回到雙人畫面。檢查說話者口型、聆聽者反應，以及切回時的聲畫同步。

E1/E2/E3 原始設計文件及三份 approval record 為批准範圍的權威依據，保留原 bytes，含舊 DRAFT 字樣；E4 僅整合，不重新批准 E1–3。E1 DEC01–07，E2 DEC01–07，E3 DEC01–07 已核准。E0-D01 已 Owner 實際觀影驗收四句完整順序、雙人聲線一致、各嘴型、台灣華語與聆聽反應自然；其來源 SHA bdb3bf14259d9c7197a1a78e0414201999133fe5004783d7448f14b59f6f923a；這是可行性樣片，不是新版 native runtime。同一樣片逐句實際時間未確認（E2 evidence JSON）。單人歷史 sample SHA cbcf08d9289ad07d6f3f428b0344fa288dc88cef1784ac45376f7418de202ca2；個別視聽維度歷史接受，不等同新版 P1，且 720p/早期輸出交付證據有保留。不能把歷史報告或 Owner's feasibility acceptance 升級為 v1.0.7 pass。

## 3. Users
主要使用者：牧者/教師、故事創作者與影音製作人；一人可完成正典與表演、交由 CapCut Desktop 或其他經查證目標製作、再編排。可有協作者/Owner 審片；對已有影片的剪輯者提供直接匯入。不要求使用者技術學習特定 NLE timecode。

## 4. Mission & outcomes
保留原故事創作/專業編劇/分鏡/目標中立 production package；提升角色獨立演繹為單/雙人共用，並可選編排教育及故事影片。成功有兩種獨立產物：已接受的純人物影片（WF-CP01 END_ACCEPTED）或已接受的整合影片（WF-CP03 END_CP03_ACCEPTED）；L1/L2 交接是一項有界成果，不稱已製成影片。

## 5. Scope and exclusions
首版兩位同框、輪流說話，single/dual 可接 CP03；靜態經文頁、插圖、照片，PERSON／FULLSCREEN／PiP雙方向、硬切，時間和位置可調。不包含同時說話、多於兩人、任意 NLE 多軌/動畫/去背、插入額外時長、重新語音/音樂混音、原聲速度變更、發布、自動費用授權。既有音樂模式保留，非本增量重做；不得重現未授權保護音樂。無新固定模板或 Skill 數量要求。基準 28 core + 34 SW + 24 CP requirements 計 86，全部繼承（見機器矩陣）。差異只限 E1–3，禁止為簡化而刪舊能力。

## 6. Primary workflows
以兩個已批准 blueprint 為狀態/轉移權威，E2 TM01–06 為共同時間責任。
1. WF-CP01：分 task scope、mode；解析 source/speaker → 核准角色與表演計畫 → canonical/L1 → L2 查能力 → applicable G5 sample/waive 及 G6 full action → 實際影片 review G7。仍是原 G1–G7，無 G8；現行 END_ACCEPTED 直接純人物結束。
2. 選 CP03：由 END_ACCEPTED 派生新 task，不從原 terminal 加轉移；先取得 source-ready。匯入以 bounded import readiness 取得 equivalent source-ready，不造假 G1–G7。
3. E2 TM：核 master/clock、取得實際候選 transcript/逐句標記、實際聽看及 Owner 確認、建立 exact EditHandoff；無可靠 actual 可草擬但不 ready。
4. WF-CP03：INTAKE → TIMELINE → DESIGN → ASSETS/PLAN_REVIEW → PACKAGE/TARGET → EXEC_AUTH/EXECUTE → RESULT_REVIEW/FINAL_REVIEW。四關 SOURCE_READY、PLAN、EXEC、FINAL。可手動/AI 混用。全屏時語音照常播放；切回取同 t；未完成可 HOLD/停止/交接，不破壞 source。
保留 graph 終點（包括 partial/handoff/stopped 的既有範圍），不得以 partial、review-only、sample 或 imported ref 繞過 native G1–G7。

## 7. Branches & routes
新任務 mode 未知問單/雙，明示則沿用；無 mode 舊資料依 E1 相容 projection（舊證據原樣、不默寫新 native fields）。角色-only、review-only、舊故事/快速分鏡原路徑不進完整 CP01。純人物直接完結；另明示選 CP03 才開啟。匯入可為合法任意來源，不要求特定產製模型紀錄；無原稿不能聲稱 fidelity。不能把兼容 readiness 當原生完成。缺知識、源、權利、能力、時間、素材或審批→局部草案／補件／替代／停。若 user 只需 L1，正常交付且不強迫 L3。

## 8. Instruction Module semantic contracts
保留原 CP-IM01–08 等全部 required/conditional reference、preconditions、outputs 與 UIP。下列為邏輯職責（不指定 Skills 或程式）。
| Logical responsibility | Trigger & required input | Procedure/output & failure handling |
|---|---|---|
| CP-IM01/02 | 完整/局部角色；mode、source、speaker/role/rights | 舊案相容、完整/局部隔離；兩角色穩定 basis；衝突 ask/HOLD；G1/G2 |
| CP-IM03/04 | source/roster accepted | 每句表演/聆聽/plan→G3，provider-neutral canonical/L1；不稱實測 |
| CP-IM05/06 | target action | 狀態適配、能力證據/限制、獨立 sample/full authorizations；unknown job HOLD |
| CP-IM07/08 | change／實際影片 | selective stale/source lineage；影音逐句、聲線、listener/嘴型＋實際人類評審；G7 |
| TM alignment | accepted native 或 import readiness、current master/clock | candidate actual→review→confirmed（人確認）；unknown 不填、stale 重新審；EditHandoff |
| CP3 intake | native current accepted 或合法 import、mode/AV | readiness + clock/timeline；阻擋缺證，不冒充 native |
| CP3 visual direction/assets | confirmed timeline（或明示草案）、語意目的、asset candidates | 選素材與 layout、safe region、語意 anchor、可調 schedule/preview；權利/經文/文字必核 |
| CP3 plan review | current assets/clock/timeline/proposal | 驗證 boundary/geometry/rights、diff/使用者修正，整版 PLAN |
| CP3 packaging/execution | approved plan、runtime evidence、scope | L1/L2，合法工具執行（only authorized），job/輸出及可攜 fallback |
| CP3 review | actual output/exact source schedule | 客觀 mapping+audio+語意+真人視聽，FINAL/HOLD/修補；每項未證分列 |
Reference binding 按 §13；明示決定才能跨 guard；output 形制可依適用場景彈性調整，不因章名變化拒絕有語意完整的 artifact。

### 8.1 E4 v0.2 邏輯 IM 知識補充（不新增功能／Skill）
權威明細：E4_DUAL_CP_Knowledge_Behavior_Registry_v0.2_DRAFT.json 的 logical_instruction_module_reference_requirements（逐 IM 的 workflow/state/group/use ID），其 use_index 含來源、具體知識、required trigger、missing consequence、證據與限制；兩份增量 Blueprint 的每個 state 有 knowledge_consultation_bindings。原 CP-IM01–08、TM 與 CP3 模組既有行為、分類/輸入/輸出/UIP/轉移保持。
| Logical IM | Knowledge use groups（均條件式） |
|---|---|
| CP-IM01 | 原 K-INTAKE/state 相關條件；解析 mode 不自行增加讀取 |
| CP-IM02 | K-DUAL-BASIS，雙人角色設計（適用局部設計）；原 K-CHAR/CREATIVE/ACTION 延續 |
| CP-IM03 | K-DUAL-DIRECTION，逐句聲線/speaker/listener；原 K-PERF 延續 |
| CP-IM04/05 | K-DUAL-ADAPT，實際轉譯雙人 cue；原 L1/TARGET 與獨立 current capability evidence |
| CP-IM06 | 原 K-PRODUCTION、K-CHAR-ACTION 等相應條件，無額外知識 gate |
| CP-IM07 | 原 K-STATE 跨流程治理、currentness；恢復/修訂重驗有效性而非全檔重讀 |
| CP-IM08 | K-DUAL-NATIVE-REVIEW，試演/真實樣片或有界 review，雙人兩方逐句確認 |
| TM alignment / CP3-intake/readiness | K-TM-MASTER/ALIGN/HANDOFF（RM-CP05）; TM01–06 步驟/state 逐項明列；另 K-CP3-DUAL-SOURCE（RM-CP04），匯入雙人只 source readiness |
| CP3-visual-director/assets/plan-review | K-CP3-DUAL-LAYOUT（RM-CP04）有互動影響時；K-AV-PLAN（RM-CP05）共鐘/排程；K-MM-DESIGN/ASSET（RM-CP06）語意、素材、可讀性 |
| CP3-handoff/execute | K-AV-PLAN/EXEC、K-MM-TARGET、K-CP3-DUAL-LAYOUT 在具體轉譯影響時；繼承 L1/TARGET/PRODUCTION 原條件；不預設付費/API 能力 |
| CP3-review | K-CP3-DUAL-REVIEW、K-AV-REVIEW、K-MM-REVIEW；另 K-CREATIVE 在 actual pacing/framing/style 等 material judgment 時觸發 |
CP3 使用原群組但不等同 CP-IM stage：Blueprint 每一狀態明列當地 IM 承接條件式責任；K-STATE 交 CP-IM07 cross-cut。來源匯入 review 不要求虛構 canonical source 或 G1–G7。回復/失敗與終態沒有額外新讀取：在實際受影響的決策 revalidate。

## 9. Routing
intent > task scope > role mode > source type > current approval/revision > capability/authorization。不能以 target name 決定創作流程。既有 CP routing、SW P7/P8/bridge/revision 與故事 gates 不受 CP03 影響。CP03 與 CP01 distinct workflow IDs。命令/聊天意圖可同用；不要規定固定 CLI 命令或 UI 版型。

## 10. Interaction
guided 只問缺件；co-creative 出角色方案、逐句導演表、編排表；evaluative 實際聽看及檢查；direct 回狀態/交接。導演表最小欄位：event ID、anchor utterance/speaker、素材/頁/版本、起訖/派生時長、layout、placement、回切點、理由/限制；confirmed vs estimated unmistakable。提供多項 genuine options 時給差異，不必一律三選。改動呈現 diff 及 updated schedule；使用者可一次確認整表。客觀 evidence 與真人觀察分欄，無法看聽要請 Owner 實際逐項回報，不假稱已看。保留 user 原聲與自然台灣華語偏好。

## 11. HITL checkpoints
G1 source+speaker；G2 aggregate roster（各角色 basis）、G3 exact plan、G4 compatibility、G5 sample/waiver、G6 exact full scope、G7 actual result；按原契約。CP3 source-ready 包含 origin readiness/rights＋actual timeline confirmation；PLAN exact spec(asset/revision/time/layout)，EXEC exact action（路徑/外部/上傳/費用/重試），FINAL exact playable result。多決策可在同次交談各自明示批准，不推論。輸出授權與發布分開；已明示無新副作用的合法本地輸出不重複問。E4 批准只批准設計/handoff 準備，不等於 production action。

## 12. Inputs, outputs and state
概念實體依 E1–3：task scope/mode；source+script+speaker span；CharacterProfile/Roster；PlannedTimeline+utterances/cues；PerformanceResult acceptance；MediaMasterRef (digest/track IDs/rights)；PresentationClock（rational PTS/timebase、effective origin/coverage/priming/padding）；ActualMasterTimeline (speaker/exact anchor/actual start,end/evidence/revision/status/confirmation)；EditHandoff；CompositionProposal/AssetManifest/CompositionSpec（event semi-open intervals/layout/slots/anchor、desired/effective time）；target-derived output、authorization/job、actual evidence、final decision。狀態/ID/revision/digest、provenance、dependencies、approved scope、pending/failed/stale、next decision 持久可查。
E2 canonical ms 交換和 exact rational media mapping；不可往返取整累積。actual status UNALIGNED/ESTIMATED/REVIEW_REQUIRED/CONFIRMED/STALE/BLOCKED；unknown null。所有視覺間隙 PERSON，END_OF_MASTER exact。原語音不分段切接。源/歷史不可覆寫；改 script/roster 改上游相依，改 actual 時間、素材、schedule 只失效實際相依；若揭露 source 缺陷再有界重審。

## 13. Reference requirements and usage map
既有 core/SW/CP reference maps 的 required/conditional/optional 責任完整沿用；E4 baseline inventory 記全部 48 paths/hash。不因包內存在即稱 runtime consultation；保持 20 RM legacy + RM-CP01–03 既有 IDs。E4 新增提議 RM-CP04（雙人導演）、RM-CP05（時間/連續）、RM-CP06（多媒體編排），實際專業內容及 row-level requirement/rights/trigger/use map 另見 E4_DUAL_CP_Reference_Evaluation_Usage_Map_v0.2.md 與 knowledge/。這是本 delta §13 的規範性附錄，原 map 管理未改部分。當任務觸發新 required reference，應實際載入並以具體決策證明，不設必讀所有文件；如無法取得則依相依性 HOLD 或有界 NOT VERIFIED，不自稱通過。當期 target facts 另以 current runtime evidence 驗證。Owner 需批准新文本與散布，否則 E5 不包入。

### 13.1 Authoritative logical decision binding index
26 logical professional IDs（23 原有＋3 新）；原 10 groups、51 CP uses 原文不變；17 新 groups/uses（7 RM-CP04、6 RM-CP05、4 RM-CP06），68 CP/DUAL-CP use rows 及 25 SW 原有 per-use rows（verbatim index），另 legacy WF06 IM14 條件式 C01/C07/C08 委派明列。Blueprint 仍 96 / 51 states、410 / 236 transitions。整合 graph 明列 source/currentness & actual decision；不規定實作工具、檔案數、固定 Skill 分配。
1. E4_DUAL_CP_WFCP01_Knowledge_Blueprint_v0.2_DRAFT.json：E1 原圖衍生，只加 knowledge group/consultation fields。
2. E4_DUAL_CP_WFCP03_Knowledge_Blueprint_v0.2_DRAFT.json：E3 原圖衍生，顯式繼承 10 個舊 group 定義及 CP3-IM 承接，新 groups 與 K-CREATIVE 的實際構圖/節奏審查。
3. E4_DUAL_CP_Knowledge_Behavior_Registry_v0.2_DRAFT.json：唯一增量行為級索引（material ID → workflow/state → logical IM → use_id → 觸發、期望實際用法、missing consequence → subtest）；原 core/SW 文件仍為原責任的權威。兩份圖與索引冗餘鏈結須一致。
4. consultation record: material ID+source version/hash+實讀段落/具體知識、current decision/workflow/state/module/use ID、輸出影響、依賴版次、限制與未證項。缺 required 或不可讀 → REFERENCE_CONSULTATION_UNVERIFIED，HOLD 受影響 claim/action，獨立安全部分可做。只在同 material/version、decision/use、相依狀態有效時 reuse，相關修訂/恢復重核；不要求全包共讀。不以 path/hash 當實讀，不創造新 gate。
原 legacy WF06/IM14 的 condition-relevant C01/C07/C08 需實際取得對應 pacing/cue/style 知識與應用證據（可由原有責任委派），不是已知 runtime bug，也不要求新增 Skill/檔案。Archived legacy-baseline 15 references 非 active，無新引用要求。

## 14. Deterministic operation semantics (not physical API)
原 CP 8 ops exact-source / character-basis / stage-transition / dependency-staleness / portable-package / target-adaptation / action-authorization / media-evidence 以及原 state engine 6 ops 必須保持相容。可擴充或組合，WorkBench 決定接口/實作；不得將新操作硬綁額外工具架構。所有檢查回傳可定位 issue/status/evidence，無外部副作用；確定性 PASS 不推論語義、演繹、視聽或權利。
| Operation capability (semantic) | Input | Observable result / negative |
|---|---|---|
| speaker/turn & exact source | scope/mode/source/roster/plan | distinct IDs、exact spans、listener 非 speaker、順序/時間；非法/缺欄拒絕 |
| legacy/project gate | old/new state+event+approvals | 合法投影與 G1–G7/CP03 路由；wrong mode/scope/terminal bypass 拒絕 |
| master and clock probe/map | actual playable digest/streams/PTS | effective timebase/offset/D/gap facts；unresolved coverage/HOLD |
| actual timing validation | referenced master/clock/transcript/annotation+evidence+confirmation | alignment interval validity、status、currentness；energy/plan 無真人確認不可 CONFIRMED |
| asset/schedule validation | approved assets/rights status/plan/clock | complete IDs、interval、bounds/layout、PERSON fill；重疊/缺件/量化衝突拒絕；不證文字可讀 |
| target mapping/portable | L1+target facts/derived schedule | consistent lineage、requested vs effective time、documented loss/unknown；不能製造能力 |
| stale/action guards | revisions/approval/scope/job/rights | 精準 stale、核實 authorization、未知 job 停；不扣點 |
| audio/video evidence | actual result + expected source/clock/schedule | AV presentation/duration/decoded content/frame mapping evidence、limits; 真人審閱仍必要 |
應以同 fixture 重跑舊 8+6 正負例（原 exact fixtures 需取得）；舊 tooling 與 SW guards p7_check/p8_entry_check/p8_draft_check、bridge/revision 保留；參考資源引用/一致版本/清冊與輸出 contract 校驗。檢查「語意契約與具體錯誤」而不是僵化的章節名稱。

## 15. Runtime and tools
CapCut Desktop + Seedance 2.6 Flash 為 Owner E0 preference；不宣稱當期 API、自動化、模型點數/能力已核實。若明確要求 CapCut Desktop 不換 Browser；沒有桌面可用則提供精確交接與請使用者操作，保留產物回匯。可依法用本地可驗證 compositor（例如具備合成/PTS 檢查的工具），不是強制 backend。L1 必有、L2 目標衍生、L3 有能力且明確批准才行；無可執行工具可交 L2，不宣稱成片。首測優先重用合法舊 source、低成本本地測試；正式新生成或付費另批准，不等於 E4 批准。工具能力、版本、實際 command/exit/status/trace、actual output digest 必記；模擬只稱模擬。

## 16. Safety, privacy and rights
有權源素材、使用者授權音訊/照片/肖像/經文版本；不將檔案存在等同散布或上傳同意。避免外送敏感素材；不擅自複製聲音。缺權利標 pending/HOLD；精確經文不得編造或誤標版本；不擅加外部音樂、改原聲。新專業指引為 project-authored AI-assisted，Owner 核准前僅內部審閱。既有 package 原權利/限制不擴張；review ZIP 不含使用者影片、圖片、基準 plugin bytes。

## 17. Failure and recovery
資料/來源/權利/actual 缺失→補證，允許有界草案；不確定 target→可攜 handoff/HOLD；layout 遮擋→調尺寸/位置/全屏；time overlap→明示局部衝突/修正，不靜默置換；AV mismatch→查 source timebase、target mapping、原片品質，必要時回修相依範圍；未知 job→查狀態，不盲重送；未有 output→wait；Owner 不接受→修正/重審 exact version。停止不自動取消外部 job，純人物 accepted source 不破壞。記錄問題、限制、可恢復點與下一決策。

## 18. Acceptance criteria and release gates
24 DCP-REQ/AC 見機器矩陣。P1 舊單人 project 可直接完成；P2 真實單人＋兩頁相應經文＋回切；P3 候選原生同框雙人逐句輪流＋全屏插圖或 PiP（建議兩者皆測）＋回切。單/雙人 import 額外驗證。所有正式 P1–P3 要 installed candidate provenance、實際可播放 output、原始素材/計畫/批准映射及 Owner 視聽；不是只有 L1 或 simulated trace。
客觀驗收：使用 E2 §6 的共同 clock、有效 frame coverage、CFR 切換 ceil（不到一幀遲延）或核實 VFR，切換衝突明示。PTS origin、decoded audio 內容/連續/offset/有效時長、各切點前後對照同 t master、PiP 畫格及尾端；音訊編碼差異依可聽可證 mapping 記錄，無任意毫秒嘴型保證。可解釋尾端差建議最多一個輸出 frame，仍須 Owner 確認，避免截尾、無授權變速/重播。真人完整觀看與逐句/逐段：原文、說話者、聲線、各嘴型/聆聽、語意/讀字/遮擋、原聲及回切；缺任何核心證據即未驗證。正式成片需 Owner FINAL。
分層 gate：
- Design approval（E4）：確認 24 requirements/30 cases、86 inherited mapping、專業資料及 test limits；不等產品 PASS。
- E5 handoff：另行格式/preflight/完整性驗證及授權，不由 E4 私自 build。
- Candidate build/local: version/manifest/diff/guard/Skill consultation/legacy regressions，實際輸出逐層。
- Product acceptance: P1/P2/P3、imports、core applicable tests、voice/continuity 及真人視聽；PASS 或有明確不適用理由，不把 BLOCKED 當 PASS；未驗證的最低路徑阻擋宣稱完全驗收。
- 發布另批准；若 external/live tests 未完成，報 exact limitation，不虛稱全功能。
Evidence status EXPECTED/STATICALLY VERIFIED/RUNTIME VERIFIED/NOT VERIFIED，result PASS/FAIL/NOT VERIFIED/NOT APPLICABLE；設計靜態覆蓋不產生 runtime PASS。

## 19. Test cases and execution order
權威新增案例 E4_DUAL_CP_Requirement_Acceptance_Matrix_v0.2_DRAFT.json：30 cases 各含 test ID、preconditions、input、steps、observable result、requirements/acceptance IDs、target layer、expected/result；所有 candidate results NOT VERIFIED。原 37 CP-T01–29/CP-R01–08 保留完整定義，28 core/34 SW/24 CP 原 requirement ID 與 verbatim/mapped tests 留存。原 core T-01–22、SW 原 suite（含 P7/P8）、RC-01–04、老八 CP operations（每 op 正負）、六 state engine operations，適用者重跑；缺 exact fixture/舊本地 checklist 時記 HOLD，不將新製測試當 exact replay。
E4 v0.2 在原 T24/T28 之下新增 12 個明確子案例（T24.A–K 與 T28.A），不取代 30 個 parent cases、不增功能需求：26 個 material IDs、68 CP use IDs、25 legacy SW use rows、3 legacy WF06 delegations 具直接 subcase mapping；原 core workflow/IM index 由 T24.A 搭配原 suite。可依每個 use 參數化實際諮詢證據，不代表同一個 prompt 必須查閱全部知識。T28.A 包含靜態未知 ID、缺 state/group、錯 IM、非法轉移、舊 use 變更、缺 test、錯 source digest 等負向設計檢查；候選安裝與 runtime consultation 全部 EXPECTED/NOT VERIFIED，static validation 報告獨立。
成本優先順序：
A. baseline integrity/graph/legacy deterministic/knowledge actual consultation/controlled negative（T04–07、T10–14、T17–28、T30），不使用外部生成；如涉及真實缺陷片須使用合法現有素材。
B. 匯入（T08–09）用既有 source：E0 雙人在確認實際逐句時間、權利後用；既有單人片需相應內容；可以在合法本地 comp 查同鐘。這層不能抵 P1/P2/P3 原生。
C. P1（T01）取得真實 v1.0.6 project fixture（非單一 mp4）；若其受驗收結果完整、來源仍有效可重用；不用重新生成。未提供實際 project，這項目前待取得。
D. P2（T02）選已有原生單人且實際解說對應兩頁經文；使用 Owner 提供或經核准合法 exact pages；不可為祈禱片捏造經文講解。若需新源另批。
E. P3（T03）在能核實的 CapCut Desktop 或另行批准路徑，新版產生 canonical/native G1–G7 及 actual master，批准後實測；E0 可先做 import，不可冒充新版 native。付費/上傳/正式生成另批；未獲權不執行。至少兩位角色各有可見實際發言，另包含完整語意及聆聽。
F. exact output 再審（T29）及結果矩陣/發布決策。
執行證據記錄：candidate ZIP hash/version、環境/實際 client與 launcher、scenario ID、source/rights/hash、plan+actual+asset/approval IDs、工具操作/trace/exit/status+實際輸出 hash、客觀 probe/取樣方法及結果、Owner 逐項觀影決定、成本/是否授權、缺口/限制。單項測不到則 NOT VERIFIED，不採成功率平均掩蓋核心缺失。

## 20. Assumptions, decisions, recommendations and unresolved questions
**Requirements**：R01–06、三最低路徑、DCP-REQ01–24 為本增量細化草案；繼承 86 requirements 不改原意。
**Confirmed decisions**：E1–3 三階段 design approved，DEC01–07 各自核准；E0 dual feasibility 接受，並非實測時間或候選版；CapCut Desktop/Seedance 2.6 Flash preference；1.0.7 candidate。批准對象及 sha 見三份 approval records。
**Assumptions**：舊專案資料能取得且可合法測試；經文有正確來源/譯本/合法頁；runtime 的實際 desktop、generation、codec/target capability 尚未核實。E4 review 不能保證這些能力。
**Recommendations**：先重用歷史素材作獨立 import 驗收，後測真正 candidate native；不用任意硬性 UI 模板/Skill count；新增 3 份短而可實際用於 professional decision 的 references；以確定性 guard 測 structure/provenance/authorization，不取代影音判斷。
**Unresolved questions**：真實 pre-v1.0.7 project fixture；確切適合單人經文講解的 master/合法雙頁；E0-D01 actual utterance timings；正式新生成授權/費用/環境；既有 exact regression fixtures（尤 local installed checklist）；新 knowledge 的 Owner 內容/散布 approval。均可在相應 stage 解決，不需 E4 預先做外部行動。若 E4 Owner 修改需求，重出受影響版本再批准。

## 21. Implementation handoff contract
E4 review deliverable 僅設計審查：本規格、需求/驗收機器矩陣、基準 inventory、三階段批准原件/blueprints/evidence、三知識檔與 usage map、兩份增量 knowledge blueprints、logical registry、knowledge patch ledger、static verification report 及 ZIP integrity manifest。對照 baseline ZIP hash、所有 member/原件 hash；E5 確立 authoritative approved bytes/revisions、preserve/modify/add/delete decisions、artifact provenance/rights、exact test fixtures、Workbench profile/format/validation evidence。E5 不應把缺失 runtime tests 標 PASS；實作者須保留原核心、版本一致、綁定實際知識、提供變更 diff、negative tests、真實 acceptance evidence 和 unresolved blockers。Workbench 自主選擇 Skills、參考文件位置與架構，禁止擅自發明新規格或擴張外部能力。
Owner 核准建議：「核准 DUAL-CP E4 v0.2 整合增量設計及 Knowledge Binding Enhancement、24 項需求、30 項驗收案例與 12 個知識子案例，保留 86 項既有需求及回歸測試義務；同意 RM-CP04–06 專案原創知識內容及在 Builder/Plugin 中重製與散布，進入 E5 增量 handoff 準備。」若不批准知識散布，保留內部審閱，不擅自納入成品。E5 格式驗證與發布另有關卡。
