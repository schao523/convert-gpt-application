# E4｜酷 Vibe 動畫故事導演 — AI 角色演繹導演 Delta Plugin Design Specification

**Version:** v0.2  
**State:** draft／待 Owner 完整版本核准  
**Date:** 2026-12-26（Asia/Taipei）  
**Baseline:** 實際安裝包 cool-storyspirit-director_v1.0.5_desktop.zip，v1.0.5  
**增量身份:** AI Character Performance Director（AI 角色演繹導演）；既有 plugin 功能增強，不是另一個 plugin。  
**決策權:** SC（Owner）。設計助理負責需求、驗收與交接；Plugin Builder 負責實作規劃、架構及驗證；本階段僅設計。

## 1. Plugin identity and purpose｜身份與目的

保留既有酷 Vibe 動畫故事導演（Vibe StorySpirit Director），plugin id `gpt-37ecb98690a080478ad351d953cdf07e`。既有故事、專業編劇、快速分鏡、電影敘事、非敘事音樂、製作規格、目標適配、結果回審均保護。本次新增「以指定文本與核准角色形象進行具語義及藝術表演的獨立說話影片」能力，並為故事內角色演繹提供可重用的設計接口。原資產、認可版本、身份及工作流不另行重建。

### 核准鏈與基準凍結

| Stage | Owner 決定 | 可用證據與限制 |
|---|---|---|
| E0 | 「確認完整R01語義演繹符合預期，未發現重大問題。核准 E0 技術可行性驗證，接受720p研究性成果及待驗證項目。」 | R01 30.08 秒、720p；Owner 回報原文完整、台灣華語及嘴型 Good、語義 Match。只是一個實證，不代表所有模式。 |
| E1 | 「核准 E1 Delta Design Statement v0.2，採用方案 C，首期 MVA 包含單一角色造型設計與獨立演繹影片。」 | 文字 v0.2 已核准。 |
| E2 | 「Attached is the actual 1.0.5 plugin ZIP package installed.  If no issues found, approve to proceed to E3」 | 113 成員、109 逐位元組相同、4 生成 metadata 差異無阻擋問題；三份 manifest 驗證一致。7 個既有 Skill、38 個 RM 複本（20 unique）及 helper 未變；未驗證 Windows 已安裝目錄 runtime。 |
| E3 | 「核准 E3 Delta Behavioral Design v0.1、Workflow Blueprint 及八項 Instruction Module Contracts，Proceed with E4｜Delta Plugin Design Specification。」 | 確切 v0.1 設計與 JSON 已核准；其原檔 draft 標記留作歷史，以下核准紀錄不修改原件。 |
| E4 v0.1 | draft／被本稿修訂 | 原 21 節規格、RTM、Usage Map 保留為歷史。 |
| E4.1 | Owner 核准 Audit v0.1、新增三份 Knowledge 方向及 E4 v0.2 工作 | 「核准 E4 Knowledge Consultation Audit v0.1，採用三份新增專業 Knowledge 的設計方向。Proceed with E4.1 Knowledge Enhancement，修正知識查閱綁定並設計三份 Knowledge Markdown，完成後更新 E4 至 v0.2。」全文與路由 amendment 尚待核准。 |
| E4 v0.2 | **draft／待整版核准** | 本規格＋WF Blueprint v0.2、RTM v0.2、Usage Map v0.2 與三份 Knowledge v0.1；未開始 E5。 |

**精確來源凍結**（完整原檔保留，以 hash 確認；E5 交接時採相同版本）：
- `E1_Vibe_Character_Performance_Director_Delta_Design_Statement_v0.2_Approved.md` — SHA-256 `d8ba15a8e18f91725d189e9019a21b4e15e1b90ebcbbbbf7db5ad863375c8fb0`
- `E2_Vibe_Character_Performance_Director_Baseline_Manifest_v0.2.json` — SHA-256 `3377b1fb2c182381d303cbea75129ca85fe2203bf3225ece00e5f1ad12940f1e`
- `E3_Vibe_Character_Performance_Director_Delta_Behavioral_Design_v0.1.md` — SHA-256 `3686df978a96e3b679dfb3b9de686199e30c2fc11309be3a54be74e191563a3e`
- `E3_Vibe_Character_Performance_Director_Workflow_Blueprint_v0.1.json` — SHA-256 `53c9a229d51049c2baa68e4589f78f75f74c886a2173f2daf04699a18f80943e`
- 實際安裝 ZIP — SHA-256 `50a59ecbd2688c7bd421f3414dd4579cbcea4d0b0cff12c7422b1b12e1decf97`。
- E2 Baseline Impact Analysis v0.1；E0-T01-A R01 Complete Review v0.1 和 Owner Evidence Update v0.2（研究證據、非 provider 規範）。

- E4 Knowledge Consultation Audit v0.1 — SHA-256 15ff7527069872046cdb47f51a7e7a1d9c345853f1c3de7069e2be3fcae7243f（KC-01–07，Owner 核准）。
- E4 Specification v0.1 歷史原件 SHA-256 de27a8015513a9e74d161627fccfce789f3b34b14f1d4fc60566388c262630eb。

本規格將已核准 E1、E2、E3 操作化，並依 Owner 核准的 E4.1 Audit 修正知識與範圍路由。除本版明列的 draft amendment，不變更 E3 核准原文；E4 的新增 CP-REQ/AC/Test 編號、具體驗收與 Builder 交接約束是待核准規格，不代表實際新能力已完成。

## 2. Approved Design Statement｜E1 v0.2 完整原文

以下為核准原件的精確文本（原件不變更；以 SHA-256 核對）。若 E4 與核准範圍矛盾，停止，請 Owner 決定，不以 E4 草案默默改寫核准原意。

```markdown
# Design Statement

Version: v0.2
State: approved

## Audience
既有「酷 Vibe 動畫故事導演」的使用者，尤其是希望將文本轉化為生動角色演繹影片的內容創作者、教師、教牧工作者與故事影片創作者。（不限教牧用途。）

## Context
使用者已有指定原文、角色構想、參考照片或故事對白，希望呈現具有鮮明角色形象與感染力的表演，而非僅播放旁白或讓虛擬人物機械地讀稿。新增能力定位為既有「酷 Vibe 動畫故事導演」的功能增強，保留原有故事導演使命。（核准的方案 C：兼顧獨立角色演繹影片及故事內角色表演；首期以單一角色、指定文本的獨立演繹為最小可行應用。）

## Problem
把文字轉成聲音和嘴部動作，並不等於具備表演品質。創作者還需要一個符合內容、受眾與演繹目的的角色造型，以及可辨識、可重用的角色設定，讓聲音、語調、節奏、情緒、臉部表情、眼神及肢體動作與文本語義和角色特質相符；同時確保指定原文不被擅自改寫，角色表演自然、連貫、適合情境。造型若未先得到使用者認可，可能造成形象不符、角色漂移或不必要的重製。這些要求難以僅靠一般文字轉語音或通用影片提示獲得一致結果。此為待解決的創作需求，不是對既有插件缺陷的先驗判定。

## Application role or method
新增「AI 角色演繹導演（AI Character Performance Director）」角色，結合兩項能力：
- **角色造型設計（Character Design）**：支援三種已核准的角色設計途徑：(1) AI 依角色概念及情境設計原創虛構角色；(2) 根據使用者提供的本人或經授權參考照片設計或沿用角色形象；(3) 沿用既有故事中已核准的角色。協助使用者形成可審閱、可重用的 Character Profile（角色設定卡），描述角色身份與性格、外貌、年齡形象、服裝、視覺風格、聲音及表演特質，並由使用者核准角色造型。尊重人物肖像的授權與原有故事的角色設定；優先重用既有設計能力，不假設已存在的實作方式。
- **角色演繹指導（Performance Direction）**：以使用者指定的文本、已確認的角色、演繹目的及情境為依據，提供專業的語義詮釋和表演指導，將文本意圖轉化為一致的聲音、情緒、表情與動作設計。使用者保有對原文、角色詮釋、角色造型、表演品質及最終作品的決定權。
整體作為既有故事導演的增量能力，而非替代其原有功能。只在使用者明確允許時改寫原文；不假定所有表演細節或跨影片一致性均能被生成技術精準控制。

## Desired outcome
使用者能依選定途徑取得或沿用符合演繹目的的角色造型，以及可審閱、可重用的 Character Profile；角色形象由使用者認可，作為其演繹作品的角色依據。使用者亦能從指定文本取得一份可理解、可審閱、可用於影片製作的角色演繹設計，並以實際成片判斷：原文是否忠實呈現、目標語言是否自然、嘴型是否同步、情緒與表情及動作是否符合語義、角色是否在單支影片內保持一致。對首期單一角色的應用，應能獲得使用者認可、適合預定用途的完整演繹影片，而非僅有文字或一段會說話的畫面。重用角色設定是設計目標，不等於已驗證跨影片人物或聲線鎖定能力；未來支援故事內角色表演是方向，不視為首期已完成或已驗證的能力。

## Style and tone
專業、具體、貼近作品的目的與受眾；尊重原文含義及角色性格，讓角色造型、視覺風格與表演自然、生動、適切而不過度誇張。以繁體中文與使用者溝通，若作品使用華語，優先考量自然台灣華語（其他語言依使用者需求）。教牧及禱告等情境須莊重而真誠，兒童故事、戲劇、教學等則依不同情境調整，不以單一造型、風格或情緒套用所有作品。
```

## 3. Intended users and context｜使用者與情境

主要：已有要說的精確文字，希望得到符合人物、受眾與作用的生動影片的內容創作者、教師、教牧工作者、故事影片創作者。可為禱告、教學、見證、角色獨白、敘事片段等，不限信仰或角色造型。以繁體中文互動；華語內容優先自然台灣華語，其他語言尊重使用者明示。初次與進階使用者均可走受控流程；已有角色/文本/決策直接重用，不要求重新批准未改變且可驗證的一樣資料。應適時推薦具體創作選項而非代替 Owner 判斷。

## 4. Mission and success｜主任務、完成界線

由給定原文、合法角色來源、目的/受眾及語言開始，產出核准角色設定與語義表演規格，經正典/L1、如需 L2/L3、實際回傳完整影片，可靠證據驗收以及 Owner 接受該影片版次。完整任務成功僅 END_ACCEPTED。角色卡、L1 或 L2、已提交作業、小樣、部分影片皆是有效但不同範圍的成果，不以此冒充完整影片。Key quality：原文完整忠實、目標語言自然、嘴型同步、語義與表情動作適切、該片角色一致性；另核對實際媒體品質及對已核准非核心設定的差異。E0 的 720p 接受只對 R01，不是永遠的規格降低或量化品質基準。

## 5. Scope and exclusions｜增量範圍

| Delta | E2 核准方向 | E4 增量結果 | 既有保護 |
|---|---|---|---|
| D-01 | 專用獨立演繹入口 | 依意圖啟動 WF-CP01 或指定局部結果 | 既有 routing/Quick Storyboard/Professional 不中斷 |
| D-02 | 三種角色來源 | AI 原創虛構／本人或授權照片／既有核准角色 | 權利、既有角色 canonical identity |
| D-03 | Character Profile 與造型核准 | 可追溯版本、視覺依據核准及重用 | 個別變更不覆寫故事角色；不假定跨片鎖定 |
| D-04 | 原文與角色語義表演 | 鎖定口播與非口播分離，cue sheet、聲音與表情動作 | 保護原文、既有劇本及核准程序 |
| D-05 | Provider-neutral canonical/L1 | 共用既有正典與可攜角色演繹交付 | 不建立競爭的第二正典或斷開 L1 |
| D-06 | L2 capability adaptation | 查當前能力、差異、target-specific representation | 不以派生改動核准意圖 |
| D-07 | 小樣/完整製作、L3 選用與外部交接 | 獨立授權、費用、結果/重試證據 | 不預設直接 CapCut API、不假造執行 |
| D-08 | 實片品質回審 | 原文/聲音/嘴型/語義/身份/客觀媒體/Owner 接受 | 舊故事 R5/R6、rough/final、公佈門檻不降低 |

首期 MVA：單一角色造型設計＋指定文本獨立演繹影片；三種造型途徑均須支援規劃與核准，實際可用照片功能依目標檢查；概念稿或合法替代方案不是照片生成成功。支援引用已核准故事角色與可審候選回輸，保留未來故事內表演方向；本次不要求全新多角色影片、自動生成多幕故事、長片、跨片角色/聲線精準鎖定、聲音複製、任意平台的精確情緒/音素控制、固定 1080p、固定費率或無人批准全自動發布。既有故事回輸需走原流程、原核准及版本關係。原功能不因首期範圍被刪除。

## 6. Primary workflow｜主流程與狀態

候選完整行為圖：E4_Vibe_Character_Performance_Director_Workflow_Blueprint_v0.2.json（SHA-256 d9242000a6525e351cbc02906b0cfbbb2fd6737995806263a5cc0c5114b172b5）。以已核准 E3 WF v0.1（74 states）為精確基準，v0.2 明確增加 character-only、review-only 隔離支線與每 state consultation groups，共 96 states、7 terminals、G1–G7 仍不可繞過；結構驗證兩個局部支線無法到完整片執行或 END_ACCEPTED。此為待 Owner 核准的路由 amendment（KC-07）及綁定（KC-01–05），未改 E3 原件；靜態圖不等於 runtime gate 或查閱通過。

| Phase | 主責 | 輸出 | 核准／轉移 |
|---|---|---|---|
| P1 Intent & Locked Script | CP-IM01、07 | 用途、語言、精確口播文本、來源/版次、任務範圍 | G1 SOURCE_REVIEW；原文已明示照念可記錄已確認。不足等候。 |
| P2 Character Design | CP-IM02、07 | 角色候選、Character Profile、實圖或明確文字概念、素材權利 | G2 CHAR_APPROVAL；核准確切 visual basis。付費或外傳的預覽先另授權。 |
| P3 Performance Direction | CP-IM03、07 | 逐段語義、語調停頓、表情眼神動作、場景/聲音限制、估時 | G3 PERF_APPROVAL；核准演繹版次。 |
| P4 Canonical & L1 | CP-IM04、07 | 正典演繹設計及 L1 可攜交付、依賴與缺件 | L1-only 可 END_HANDOFF；需要製作才適配。 |
| P5 L2 Target Adaptation | CP-IM05、07 | 目標識別、當前能力、差異處理、L2 派生 | G4 TARGET_APPROVAL；關鍵限制待換目標或回上游。 |
| P6 Production | CP-IM06、07、08 | 小樣/全片、外部交接、job/result、成本記錄 | G5 SAMPLE_CHOICE：小樣或明確略過；小樣動作獨立核准並回審。G6 FULL_AUTH：完整製作與每次重試/外傳另授權。 |
| P7 Review | CP-IM08、07 | 完整影音品質證據、差異/缺口及修復、結果 | G7 FINAL_APPROVAL：對實際完整影片的 Owner acceptance；無核心缺口。 |

**局部任務（新增明確支線）：** INTENT → LOCAL_CHAR_INPUT 等局部造型狀態（角色來源/權利、Profile、獨立圖像動作授權、造型批准），無假造原文，角色-only 終止於 END_PARTIAL；INTENT → REVIEW_ONLY_INPUT / REVIEW_ONLY_REVIEW / REVIEW_ONLY_RESOLUTION，缺比較基準/音訊標 NOT VERIFIED，僅作有界 review、非全片核准。兩條支線保留暫停/恢復與安全停止，與影片執行隔離。明確要求完整影片時另從 START/INTENT 起新範圍，重查 G1–G7；依賴及確切已批准資料可合理重用。原「只要局部設計」路徑限需要原文的演繹設計。

核准只覆蓋精確 stage、素材、版次、動作與範圍；全片批准不能來自小樣批准、造型核准或研究通過。已確認內容僅在可追溯、未變更及完整授權條件下重用。

## 7. Alternatives, failures and stop｜替代路徑與終態

- END_ACCEPTED：唯一完整影片成功；不得繞過 G1–G7。END_HANDOFF：明確取得 L1/L2 或可執行/待驗證交接。END_PARTIAL：只取得所需設計或不足的結果。END_STORY_ROUTE：使用者選故事任務，轉原工作流程；END_STOP：使用者停止；END_DECLINED：拒絕條件；END_UNRECOVERABLE：安全恢復不可行。六個非成功終態不稱完成主影片。
- 不必先強迫故事編劇/5–10 幕；若要求故事或快速分鏡，使用原工作流程。局部角色或演繹設計可交草案/已核准部分。沒有正式 target 可交 L1；無工具 L2/Codex 待驗或可交接，不代替實片。
- 超長文與時長衝突：原字保留、延長或分段；另核准改稿才產新版。未知目標能力：保留 canonical，檢查當前證據、換目標或受控降級；核心不符不自動接受。
- 階段出錯或需修補：回受影響狀態，保留未改核准與歷史證據；若費用/素材/範圍不同，重新授權；無可靠 job 狀態禁止盲重試。使用者可暫停或停止，停止不聲稱外部 job 已取消。

## 8. Instruction Module contracts｜八項 E3 核准契約

下列為精確 E3 §4 契約的操作摘要。完整 E3 §4（其 Inputs, Preconditions, Procedures, Outputs, Interaction, Transitions, Stop/wait/completion, Error/recovery/safety、RM、Acceptance）與 §5 UIP 原樣作本規格依賴。不可縮減責任，亦不等於 8 個新 Skill。

| Contract | Classification | 觸發、輸入與可觀測輸出 | 轉移和邊界 |
|---|---|---|---|
| CP-IM01 任務路由與文本鎖定 | primary | 新任務/恢復；原文/目的/語言→scope、route、確切原文版次 | UIP01/02，G1，既有意圖回原路由 |
| CP-IM02 角色造型與核准 | primary | 角色未選／改版；來源、權利、人物目的→候選/角色卡/視覺依據 | UIP03、06、07；G2；不能擅傳、假稱實圖 |
| CP-IM03 語義及演繹意圖設計 | primary | 已確認角色和文本；段落及風格→cue sheet、限制、估時 | UIP04；G3；改原文或造型回相應核准 |
| CP-IM04 正典演繹規格與可攜交接 | primary | 已核准設計→共用 canonical/L1、資產與 provenance | UIP05；L1-only END_HANDOFF 或 IM05；無目標仍能交付 |
| CP-IM05 目標能力、L2 適配與差異決策 | intent-triggered | 目標/相容證據→L2、差異和批准 | UIP05；G4；unknown 或重大差異停止執行，換目標或回上游 |
| CP-IM06 受控試演、製作與外部交接 | intent-triggered | 已核准目標、成本/上傳/job 決定→小樣/全片或者外部交接及實際結果 | UIP06/07；G5、G6；不得盲重試、假成片 |
| CP-IM07 版次、授權與跨階段保護 | cross-cutting | 狀態、相依、批准、資源及 job 變更→版次記錄、stale、下一決策 | UIP08/06；所有階段；確認 exact revision/action，有衝突停 |
| CP-IM08 實際影音表演驗收 | intent-triggered | 實際影音、要求、可靠證據→逐項 review、修補、Owner acceptance | UIP07；小樣回 IM06；全片 G7；無核心證據不 PASS |

### E4.1 知識查閱契約 amendment（KC-01–07）
以下補充已核准 E3 §4/5，不改其原件。每 decision 的完整觸發、材料 ID、知識要素、必要性、用法、權利及 fallback 以 §13、v0.2 Workflow Blueprint 及 Usage Map 的相同 group 為準；不是指定 8 個新 Skill。觸發後 required consultation，非所有材料每回合必讀；P 規則 exact structured retrieval（不逐字複製），C 及新增 CP 為 advisory，必須具體應用。

| IM | 知識契約補強 | 可查觀測輸出 |
|---|---|---|
| CP-IM01 | K-INTAKE，P05 狀態/來源、C07 格式、P01 §6.7 精確口播；純意圖不假造文本 | 明確路由/原文範圍；角色-only 不需原文；review-only 有界 |
| CP-IM02 | K-CHAR，P01/P05、C08、適用 C05 與 RM-CP01；K-CHAR-ACTION 在外部參考/圖像能力及 action 涉及時 P03/P04/P05、P01 與 CP01；K-CREATIVE 依實際決策 | 三途徑、Profile 錨點、可變項、合法來源、確切實圖/文字 basis；無獨立批准不外傳／扣點 |
| CP-IM03 | K-PERF，恢復 P01/P05，C05/C07/C06（口播即觸發）、RM-CP02、CP03 驗收意圖；C01/C02/C03/C04/C08 依 K-CREATIVE | 原文語義錨點→節奏重音／表情眼神動作及適合語音；衝突時靜默與清楚原文優先 |
| CP-IM04 | K-L1，P01/P02/P05，風格相關 C08 | 正典及資產、依賴／缺件；不稱交接為成片 |
| CP-IM05 | K-TARGET，P03/P01/P05，外執計畫 P04，CP03 品質可驗性，P02 若實際包更新；K-CREATIVE 相關維度 | 查當期能力/unknown／差異，保持正典及批准品質 |
| CP-IM06 | K-PRODUCTION，P04/P05/P01、P03 目標證據、CP03 樣片風險與實際品質證據；P02 若建立包 | 逐次批准、外部作業/結果/成本、樣片非全片 |
| CP-IM07 | K-STATE 每個有關狀態/來源/相依/批准決策 P05；P01/P02/P03/P04 依正典/包/能力/外部處理 | 當前版次、適用閱讀證據、變更 stale、續作及 job 保護 |
| CP-IM08 | K-REVIEW，P01/P04/P05、適用 C05/C06/C07/C08、CP01/02/03、K-CREATIVE；目標能力變更 P03 | 逐項實片/真人證據及缺口、有界 review-only 非全片成功；實際結果 G7 獨立接受 |

新增 CP01–03 logical IDs 為候選材料識別符，不是指定部署檔名。正式知識內容待本版批准；原 RM 不改。

## 9. User intent routing｜意圖路由

| 使用者意圖 | 行為 | 結果 |
|---|---|---|
| 「讓這位角色照這段話自然地說」 | WF-CP01，明示照念→G1 記錄；不重寫或強迫故事 | 單角演繹 |
| 「設計一個人物造型」 | CP-IM02，可在非全片任務採合法角色草案/核准 | Profile，不稱影片 |
| 「原故事某角色的表演」 | 原故事 route；可引用既有角色版次及重用 CP 設計；回輸候選須原 gate | 保護原劇本/角色 |
| 「只要 CapCut 提示與可攜規格」 | 已核准 canonical 後 L1/L2；核對工具，不執行 | handoff 或待驗證 |
| 「幫我審閱這段影片」 | CP-IM08 依實片及要求；不明原文/身份就標限制 | review，不強行宣稱已核准 |
| 「Resume」 | CP-IM07 恢復狀態、核准、變更、費用與 job | 下一個安全決策 |
| ambiguous | 只問一個最重要問題；必要等待，不假定故事/獨立 | 明確再路由 |

若使用者未明確請求 CP，不將現有故事、professional screenplay、quick storyboard、non-narrative music 自動導向 CP。只造型與只審閱明確開隔離支線；缺原文的 review-only 只有可評維度，缺口標 NOT VERIFIED，不能稱完整主任務成功。

## 10. User interaction protocols｜互動協議

承接 E3 §5 UIP-CP01–08，guided/evaluative/co-creative/direct 模式。每回合預設最多 1 個 consequential question；清楚信息直接沿用；造型、語速或目標取捨提供 2–3 個真有差異選擇，必要時等待。可先做可逆非重大草案，明確 assumptions；不得假設必需原字、權利、付費、素材或 exact approval。

| UIP | Mode | 決策 |
|---|---|---|
| CP01 | guided | scope/route、用途語言 |
| CP02 | evaluative | 精確口播範圍、改稿與版次 |
| CP03 | co-creative | 角色來源、權利、造型與 visual basis |
| CP04 | co-creative | 演繹語義與時間/風格取捨 |
| CP05 | guided | canonical 後 target/能力/差異或交接 |
| CP06 | guided | 每次費用、上傳、執行與重試 |
| CP07 | evaluative | 實際影音、缺口及指定結果接受 |
| CP08 | direct | 恢復、衝突、權限、job status、停止 |

暫停記錄 stage、批准、草案、假設、資產/版本、job、下一待決事項；恢復不自動認為新批准。完整互動具體 stop/wait 語意均以 E3 原契約為準。

## 11. Human-in-the-loop｜人類決策權

G1–G7 如 §6，只適用完整演繹路徑；角色-only 仍需精確造型及外部 action 批准、review-only 只對實際證據報告，不繞過完整 G7。另有行動授權：圖像預覽、上傳、外部提交、試片、正式片、重試、發佈。需記明動作及目的、來源與外傳範圍、目標/模型、預計費用及核准上限、數量與重試範圍、版次。用戶明確批准指定免費本地工作不等於外傳；執行前重新確認當前條件，改變即重新請示。外部工具亦依其當前確認機制，不能用 handoff 代掉。Owner 實際回審可作可溯源證據，不偽造獨立觀眾。舊故事 rough-cut independent actual audience、R5/R6、final-cut 與 publish 分開的規則照舊；R5 原本 preproduction 敘事、可行性判斷，不附加 R6 或 rough-cut 才需的真人觀眾條件。

## 12. Inputs, outputs and state｜資料、成果、狀態語意

資料要求為概念性契約，非指定實作 schema：
- Intake：task/目的/受眾/語言、精確口播、來源及期望時長/比例；未定可逆條件明示。
- Locked Script：原始精確文本、版次、來源、口播/非口播區分、核准關係、順序；原文不得自動改寫。發音註記獨立。另版潤稿要新核准。
- Character Profile：穩定角色識別及版次、來源三途徑之一、角色定位/性格/年齡形象、臉部/髮型/服飾/視覺風格、聲音/語言/表演特質、資產引用與權利、核准 visual basis（實圖或文字）、可用與待備狀態。既有角色引用原 ID/version，不覆寫。
- Performance Cue Sheet：完整依序的語義段落與原文錨點、語義意圖、語調/節奏/停頓、眼神/表情/手勢/肢體、鏡頭/聲音限制、估計時間、驗收要求；表演註記不作口播。語義節拍不等於多幕。
- Canonical Production Spec + L1：延用 RM-P01/P02/P05 的正典、資產、依賴/缺件/版本/核准；provider-neutral，較完整才稱可攜，未備明示。L2：與 canonical 追溯之目標能力及適配表達、限制/差異、核准、待驗。
- Production/Review：目標/實際 job ID 如可得、預計/實扣分離、輸入版本、輸出媒體識別/可播放性、時長/比例/解析度、技術檢測與真人回報分列、逐項品質結果、缺口/補證/修復/Owner final decision。未證實費用標 unknown。
- State：project/task identity、active flow、stage、各原稿/角色/演繹/正典/派生/媒體 identity 及相依、approval scope、stale/缺件、權利、job/evidence、pending decision；同一版本確切批准，若依賴變更只失效相依結果，保留歷史。終態分類 §7。

## 13. Reference material evaluation and usage map｜參考資料與行為綁定

權威 v0.2 companion：E4_Vibe_Character_Performance_Director_Reference_Material_Evaluation_Usage_Map_v0.2.md（SHA-256 0db034ee384104a159ff251b8b4a0b3b965b1d9b08f07eb347d68b853900c177）。基準 20 unique RM / 38 copies 不變；本版增 3 份原創 draft。逐檔 evaluation 與 10 decision groups／51 distinct use rows（不含舊 story-only 路徑）均在 Usage Map，與 Workflow Blueprint state group 互相對照。

| Material ID | 新原創 Knowledge / 主要用途 | SHA-256 |
|---|---|---|
| RM-CP01 | E4.1_Knowledge_A_Character_Design_Visual_Continuity_v0.1.md — IM02/08，造型與角色一致性 | f29472d4df9a288c0c78597ca48a22903a3d5eccee006304308a60a922027129 |
| RM-CP02 | E4.1_Knowledge_B_Semantic_Speech_Expressive_Performance_v0.1.md — IM03/08，語義語音、自然台灣華語及表演 | ffe1fc807dc2c51929c4a6da4741022629d86c9d2c4d39bba7e2ba7be41e525b |
| RM-CP03 | E4.1_Knowledge_C_Audiovisual_Performance_Quality_Review_v0.1.md — IM03/05/06/08，實際影音品質回審 | dd4cea46a9a989f9c940e830beff7fd8ce6ee741a5e5fc1affe7a4fefe29d208 |

三份內容為專案原創實務指南、advisory，非外部權威或實證、不是模型技術綁定；Owner 已核准設計方向，全文待核准，核准後按觸發必讀。既有 P01–05 以 exact structured retrieval 使用規範，C/CP 為必需觸發下的專業建議；S/W 按既有 story/professional route、原有閱讀及 gate 不變。參考素材使用與第三方 rights 見 Usage Map，未新引外部第三方知識，不默許公開分發。

**實際查閱規則：** 依 decision group 在相應決策前取得實際內容，記 state/IM/decision、material ID/version 或 hash、access/章節或實際要點、具體應用於作品和限制、何時重核。可重用相同版次有效可追溯閱讀證據，不得只列 ID/檔名、hash 或聲稱已讀。未觸發不強讀整個知識庫。缺 required RM/可靠查閱證據標 REFERENCE_CONSULTATION_UNVERIFIED，阻擋相依主張、行動及完成；安全無依賴局部工作可繼續。缺當前供應商能力證據 TARGET_CAPABILITY_UNVERIFIED；缺實際 audiovisual evidence NOT VERIFIED。

**衝突與優先次序：** 批准精確原文、角色、權利及安全優先；P 規範保護正典/適配/執行/來源；C/CP 專業意圖服務作品。C01 Level 5 靜默 vs C06 快節奏建議，按 C01 定視覺節奏並優先口播清晰、批准語義與靜默，不自動加配樂。C07 的雙語例或舊 alias 不使它們成為口播或存在檔案，P01 exact text 與非口播分離優先；使用 stable IDs 及合法實際檔案，禁止臆造閱讀。若 legacy RM 需實體修訂須另批。RM-P03 不證明當期 provider/費用；E0 只供已核准個案研究。Knowledge A/B/C 不證明嘴型/發音/identity 或語義實際達標，仍須可靠真人真實影音評閱。

## 14. Deterministic operations｜可確定操作契約

不規定是程式、工具、指令或其他架構，要求可重複核對、拒絕不合：
- CP-DO01 精確來源：比較原始原文及口播段落覆蓋/順序，保持精確文本；不以自動正規化或刪字實質改稿。實際音訊仍須聽評，不以文字 hash 代替。
- CP-DO02 角色/素材/版次：核對 identity、來源、核准 visual basis、權利與實際素材狀態。
- CP-DO03 守門及終態：檢查當前 stage、必要核准、精確版次與動作範圍，任何缺少的重要核准不可進入執行或 END_ACCEPTED。圖無 bypass 不證明 runtime 實作。
- CP-DO04 相依及 stale：核對 canonical/derived、原文或角色/target 改變造成的相依失效，不擅改正典或所有無關資料。
- CP-DO05 可攜交付與基準：核對實際基準 ZIP identity/version/manifest、資產依賴、實際交付物及內容一致性、既有功能 preservation。
- CP-DO06 目標適配：記錄能力出處、依據、可用/不支援/unknown、控制等級及差異；無當期證據不得標支援。能力本身是實證判斷。
- CP-DO07 實際 action/job：核對 exact 授權、預算、上傳範圍、先前 job、實際結果；工作未知不盲重提，成本估計與實扣分離。
- CP-DO08 媒體結果驗證：對檔案實際存在、可播放性、時長/比例/解析度等取客觀證據，核對關聯版次與缺口；音素同步、發音與表演語義由可靠影音/真人評估，非單一 deterministic score。

## 15. Tool, data, runtime and service requirements｜能力及依賴

沿用 1.0.5 已有正典、交付、目標適配及狀態/執行回審能力。不增加首期必需的專屬外部 API；Builder 確認實際 runtime 可用工具、輸出及檔案處理。可生成角色實圖時依法用可用工具並取得所需批准；無能力則可審文字概念、待備實圖或換合法路徑，別聲稱生成。影片模型按當前 target identity、模式、有無音訊生成/台詞/參考圖與控制能力、限制、預估及費用查證；不予固定。CapCut + Windows Codex 為 E0 已取得研究成果的優先候選路徑，而非一定有 ChatGPT CapCut connector。L1 離線可攜；L2 為目標派生或明確待驗交接；L3 僅在直接 tool/runtime 已驗證、授權完備時。E0 8.096 秒 Seedance 2.0 Mini 小樣使用者回報 15 點；30 秒 Seedance 2.6 Flash 曾回報預計 300 點（實扣未證實），完整 30.08s 720p 已 Owner 接受。不得推定今天同樣模型、可用性、費用或特性。若平台限制不能滿足核心要求，停止、換目標或在非核心要求上取得明確差異批准，不能默認。

## 16. Safety, privacy and rights｜安全及權利

虛構角色原創設計、授權照片或既有獲核准角色均要記來源及允許使用範圍；合法照片參考不等於可複製真人聲音、冒充第三人或外傳。不得擅自外傳私人人物素材、聲音或原文，另確認作業目的/目標、使用權與必要材料，最少資料；未獲權利則選合法原創替代或停。不得製作欺騙性未授權形象/聲音，也不越過平台安全規則。原文及表演意圖忠實，不自行替用戶作重大内容決定。對所有外部服務費與公開發布另作批准；不裝入驗證用私有影片、影像或聲音。Reference Map 保留獨立權利限制，沒有公開再分發或衍生授權不得擅自擴大。既有音樂工作流保留受允許的原創和使用者提供素材等安全用途，不新增重製受保護音樂。

## 17. Failure and recovery｜失敗策略與修復

| Condition | Detection and safe handling | Resume |
|---|---|---|
| 缺原文/權利/角色核准 | 不執行；保留缺件或安全草案，問一項關鍵資料 | 取得 exact 確認回正確 stage |
| 時長不自然、目標無能力或 unknown | 說明差異；延長、分段、換目標或非核心差異核准；不改原字 | 取得新要求/目標批准後再派生 |
| 報價、外傳、不確定 job/點數 | 停止；先查作業狀態、核對費用，不能盲重試 | 當前條件與明確新授權 |
| 作業失敗、缺素材 | 保留原文、角色、已批准版本與報錯，不假造成片 | 補件、可交接、回正典或停止 |
| 實片核心失敗/重要證據不完整 | 不標 PASS；核對實際媒體、補人類聽看、最小修補；不僅依截圖判同步 | 新版局部回審，必要重生先授權 |
| 既有流程與 CP 衝突 | 停止新路由，核對任務意圖與版本，保護原 gate | 只按核准原路由或正式差異批准 |
| Owner 暫停/撤回 | 停止新的操作，保持歷史與當前外部 job 實際狀態，取消另需可用能力及批准 | 明確恢復、重新檢查 scope/rights/job |

## 18. Acceptance criteria｜24 項增量需求及驗收

附 E4_Vibe_Character_Performance_Director_Requirement_Acceptance_Test_Matrix_v0.2.json（SHA-256 6c723a1ebc88a3ec5b0827311e8c044d409107d8a576a17a4a06db5e69d393eb）為詳細機讀矩陣；既有 24 個 ID 不變，v0.2 明確補強知識綁定、證據、三份新 Knowledge、局部路由與個別核准。以下為全項；state = draft。

### CP-REQ-01 / CP-AC-01 — 獨立演繹入口與既有路由
- Deltas: D-01；Modules: CP-IM01；既有關聯: REQ-001/002/003/004/017；SW-01。
- Requirement: 辨識獨立角色演繹、既有故事及局部需求；單人獨立任務不強制編劇或五至十幕；既有故事及其 gates 不受影響。 只造型及只審既有影片的明確意圖走有界隔離支線；無需發明口播或強迫完整生成。
- Acceptance: 對明確獨立禱告直接進 WF-CP01；既有故事、專業編劇或快速分鏡仍在原流程；局部需求輸出有範圍。 局部支線不能到達 FULL_ACTION、SAMPLE_ACTION 或 END_ACCEPTED；review-only 缺比對基準標 NOT VERIFIED；另起完整任務從 G1 開始。

### CP-REQ-02 / CP-AC-02 — 原文鎖定與精確忠實
- Deltas: D-04；Modules: CP-IM01/03；既有關聯: REQ-002/005/011/014。
- Requirement: 記錄精確口播原文與版次；所有口播段落無增、漏、改、重複或調序，非口播指令分離；另版改稿須明確核准。
- Acceptance: 逐字比對原文與段落；任何擅改/缺漏、讀出指令均 FAIL，原文改版須重核。

### CP-REQ-03 / CP-AC-03 — 三種角色來源及權利核對
- Deltas: D-02；Modules: CP-IM02/07；既有關聯: REQ-002/006/014/020。
- Requirement: 支援原創虛構角色、本人/授權照片、沿用已核准故事角色；辨明人物/素材來源、權利、缺件與外部能力。 依 K-CHAR 的 RM-CP01、P01/P05 與風格/表演 knowledge；外部圖像/參考能力及 action 查 K-CHAR-ACTION。
- Acceptance: 三種路徑皆可提出設計；缺權利、素材或目標能力不可假造，不外傳；保留合法替代。 三途徑具角色錨點、允許變異、合法來源、有效視覺依據；外部動作確認 P03/P04/P05 及實際能力、權利與費用；無同意不傳/不生成。

### CP-REQ-04 / CP-AC-04 — Character Profile 可審閱與重用
- Deltas: D-03；Modules: CP-IM02/07；既有關聯: REQ-006/014/015。
- Requirement: 角色資料包括穩定身份/版次、造型、服裝、視覺風格、性格、語音、演繹特質、來源及參考素材狀態。 依 Knowledge A 設計可辨識特徵、允許變異及用途相符的造型；文字概念、實圖、既有角色版次清楚分隔。
- Acceptance: 完整可審閱設定卡；沿用角色可溯 source ID/revision，沒有跨片鎖定證據不得標已鎖定。 可查 Profile 按作品應用 Knowledge A，重要特徵/可變項/聲線意圖與核准依據分明，未承諾身份鎖定。

### CP-REQ-05 / CP-AC-05 — 角色造型核准
- Deltas: D-03；Modules: CP-IM02/07；既有關聯: REQ-004/014/020。
- Requirement: 由 owner 核准當前角色資料及實際視覺依據；文字概念批准不等於實圖批准，實際影片外觀需回審；改角色需重核。
- Acceptance: 未核准角色不能進完整製作；僅文字則明確標示；批准與圖片/上傳/花費授權分離。

### CP-REQ-06 / CP-AC-06 — 語義演繹設計
- Deltas: D-04；Modules: CP-IM03；既有關聯: REQ-002/005/006/018/021–025。
- Requirement: 以原文語義、角色及用途指導語調、節奏、重音、停頓、表情、眼神、姿態/手勢；視需要加鏡頭/聲音約束，分開口播與 cues。 K-PERF 恢復 P01/P05 並必讀 C05/C07/C06（口播即觸發），RM-CP02 及形成驗收意圖用 RM-CP03；依 K-CREATIVE 觸發 material rhythm/camera/framing/light/style。
- Acceptance: 每段具原文錨點、可辨識意圖及適切演繹指導；不虛構已可精準控制。 可出示真實該版知識查閱及具體語義錨點→語音、表情、眼神/動作的決策；C01/C06 Level 5 衝突依靜默與已批准口播優先，不機械加音樂。

### CP-REQ-07 / CP-AC-07 — 目標語言、自然語速與時長
- Deltas: D-04；Modules: CP-IM03/05；既有關聯: REQ-005/012/013。
- Requirement: 以指定語言為準；華語優先自然台灣華語；處理專名、停頓及估計時長，衝突須提出延長、分段或經核准另版改稿。 依 RM-CP02 的自然台灣華語/目標語言、讀音待確認、語速/重音/停頓與文字分離指引，不把定性設計視為精密控制。
- Acceptance: 不得為達秒數擅刪詞、強迫不自然語速或聲稱語言保證；呈現差異及 owner 決策。 與原文一致、具體語音方向及需核對讀音的項目；缺證不宣稱發音自然。

### CP-REQ-08 / CP-AC-08 — E3 主流程與獨立批准
- Deltas: D-01/03/04/05/07/08；Modules: CP-IM01–08；既有關聯: REQ-003/004/014/020。
- Requirement: 遵循 WF-CP01 核准圖；完整成片成功必經 G1–G7（G5 允許明確略過小樣）；每個批准適用精確資料與版次。
- Acceptance: 任何成功路徑不能繞過必經七 wait 狀態；批准資料有效，未確定不得自行前推。

### CP-REQ-09 / CP-AC-09 — 共用正典與可攜 L1
- Deltas: D-05；Modules: CP-IM04/07；既有關聯: REQ-003–007/011/014/015。
- Requirement: 擴充既有 Canonical Director Project/Production Specification；保留身份/版次、素材、原文、表演、依賴、驗收；L1 無 provider 依賴。
- Acceptance: 可攜輸出一致且缺件如實標記；不另立競爭正典，不以影片未生產阻止合規 L1-only 交付。

### CP-REQ-10 / CP-AC-10 — 當前目標能力及 L2 適配
- Deltas: D-06；Modules: CP-IM05；既有關聯: REQ-008/011/013/026。
- Requirement: 先正典後目標；確認當前模型、模式、參考、語言、唇同步、時長/解析度、控制強度、工具及報價，派生 L2 留存證據。 用 RM-CP03 明確設計核心驗收與目標差異，不用知識本身作能力證據。
- Acceptance: 能力未知標 TARGET_CAPABILITY_UNVERIFIED；費用/工具/模式不硬編；E0 個案非長期保證。 能力/相容性出處與品質預期獨立，UNKNOWN 不報可執行。

### CP-REQ-11 / CP-AC-11 — 重要差異、降級與相容性
- Deltas: D-06；Modules: CP-IM05/07；既有關聯: REQ-011–013/020/026。
- Requirement: 對要求分類相容、部分、不支援或未知；角色、原文、語音或演繹核心變更回上游核准；其他重要差異需明確決定。
- Acceptance: 不能讓 provider 降級悄悄改 canonical；未知或核心不相容無法直接製作，能交接或換目標。

### CP-REQ-12 / CP-AC-12 — 小樣策略與全片區隔
- Deltas: D-07；Modules: CP-IM06/08；既有關聯: REQ-009/010/016/020。
- Requirement: 建議低成本小樣，使用者可明確略過；小樣台詞、造型、發音/嘴型回審限小樣；正式全片另批准。
- Acceptance: 未確認是否試演不自行製作；小樣 PASS 不當全片 PASS；試演核准不授權全片。

### CP-REQ-13 / CP-AC-13 — 獨立的費用、上傳及外部動作授權
- Deltas: D-07；Modules: CP-IM02/06/07；既有關聯: REQ-009/020。
- Requirement: 每次 consequential action 先展示目的、素材/上傳、目標/操作、報價、預算與重試範圍，取得精確核准。外部交接環境仍須確認實際動作。 外部角色圖/參考亦適用 RM-P03/P04/P05 的實際能力、動作/費用/外傳批准及來源規則。
- Acceptance: 無同意不付費、不上傳、不提交；價格/範圍變更重新核准；登入非授權。 CHAR_ASSET_AUTH 與後續執行可查相應知識應用及個別授權；不能以造型批准執行。

### CP-REQ-14 / CP-AC-14 — 執行與實際結果證據
- Deltas: D-07；Modules: CP-IM06/07；既有關聯: REQ-009/014/016/020/027。
- Requirement: 記錄實際作業、輸入/角色/目標版次、結果及已知費用、耗時與不確定；部分/失敗/未回傳如實標示；未知執行狀態不盲重試。
- Acceptance: 提示或外部 job 不等於成片，未核實已送出 job 不重扣點；新重試須獨立核准。

### CP-REQ-15 / CP-AC-15 — 可選 L3 與安全 L1/L2 外部交接
- Deltas: D-05/06/07；Modules: CP-IM04/05/06；既有關聯: REQ-007–010/011。
- Requirement: 只有已驗證可用且已授權的目標才直接執行；否則提供 L1/L2、Windows Codex/CapCut 或人工交接可追溯資訊；等待實際回傳。
- Acceptance: 交接成功與影片成功分開；工具不可用也保留正典及合法交付，不偽稱自動化。

### CP-REQ-16 / CP-AC-16 — 客觀影音檔案及結果關聯
- Deltas: D-08；Modules: CP-IM08；既有關聯: REQ-014/016/027。
- Requirement: 以實際成片與核准版次核對時長、比例、解析度、影音流、可播放性、文件/結果關聯及可得實扣。
- Acceptance: 可讀實體影片及具體 metadata；結果缺失或不一致不能判完整；不能由解析度或編碼推導內容品質。

### CP-REQ-17 / CP-AC-17 — 人工 audiovisual 回審與關鍵品質
- Deltas: D-08；Modules: CP-IM08；既有關聯: REQ-016/018/024/027。
- Requirement: 可靠真人或實際音視訊判讀確認原文、目標語言自然度、嘴型、語義情緒、角色外觀、聲線/手勢連續性、非預期音訊；區分觀察/Owner 回報/未知。 依 K-REVIEW 查 RM-CP01/02/03 和有關 C/P 知識；實際聲畫才能驗證核心品質。review-only 允許有界報告。
- Acceptance: 關鍵未驗不得 PASS；實際原文不忠實、嘴型重大不符、角色漂移或意境嚴重錯誤不得 final accept；Good/Match 保留原評語。 逐語義段實際證據與知識查閱分開，原文/目標語言/嘴型/語義/身份缺核心證據不 PASS；不虛構定量或全片品質。

### CP-REQ-18 / CP-AC-18 — 完整成片驗收與發布隔離
- Deltas: D-08；Modules: CP-IM08/07；既有關聯: REQ-004/016/020。
- Requirement: 審查已核准要求與具體結果；Owner 對指定完整成片版次明確接受才 END_ACCEPTED；重要缺口回修/補證；發布獨立授權。
- Acceptance: 無可審閱影音、無關鍵證據、無成片批准、只交接或小樣均不得 END_ACCEPTED；發布不得自動發生。

### CP-REQ-19 / CP-AC-19 — 版本、相依及選擇性 stale
- Deltas: D-03/04/05/07/08；Modules: CP-IM07；既有關聯: REQ-011/014/015/027。
- Requirement: 原文、角色、演繹、正典、L2、作業與結果具穩定身份/版次和依賴；變更使相依核准與結果過期，部分未受影響資料保留。
- Acceptance: 角色/文本變更不得沿用過期批准或直接覆寫舊故事；恢復時重核，歷史保持可追溯。

### CP-REQ-20 / CP-AC-20 — 暫停、恢復、失敗與使用者選擇
- Deltas: D-01/07/08；Modules: CP-IM07；既有關聯: REQ-010/014/015/020。
- Requirement: 流程具有明示 wait/stop/pause/resume/failure/retry/partial/declined/unrecoverable；每回合最多一項關鍵問題，不重問已答，保留待決與 job 狀態。
- Acceptance: 暫停不偷偷執行；恢復時摘要與查過期；停止不等同取消既有 job；不合規條件阻擋。

### CP-REQ-21 / CP-AC-21 — 專業參考實際使用及證據
- Deltas: D-02/04/05/06/07/08；Modules: CP-IM01–08；既有關聯: REQ-018/021–028。
- Requirement: 依 E4 Usage Map 閱讀觸發 RM，記錄可查核的材料 ID、來源版次、應用位置/決策及限制；外部能力另查當前證據。 依 E4 v0.2 Usage Map 及 Workflow Blueprint 的 10 decision groups、51 distinct uses，在決策前實際查 triggered required 材料；正典 P 規則用 exact structured retrieval、C/CP 用 advisory，缺件、衝突、跨階段/版次重核均處理。新增 RM-CP01/02/03 核准後按觸發必讀。
- Acceptance: 缺 required reference 只阻擋依賴主張、標 REFERENCE_CONSULTATION_UNVERIFIED；檔存在不等於已查閱。 可核對 state/IM/decision、material ID/hash/版本、真實 access/章節/要點、具體設計/評閱決策及限制；無關不強讀；要求缺件或錯別名安全阻擋相依操作/主張，P03 非當期能力證據；正向/負向、conflict、review-only 和 legacy 均實際測試。C01/C06 衝突、C07 雙語與舊 alias 依契約處理。

### CP-REQ-22 / CP-AC-22 — 私隱、同意、權利與不當內容防護
- Deltas: D-02/03/07；Modules: CP-IM02/06/07；既有關聯: REQ-006/020；原 §16。
- Requirement: 本人/授權素材、不假冒、不誤導、最小必要資料；外部上傳、聲音/肖像利用、發布或擴張權限各需相應同意；不存帳密於交接。
- Acceptance: 未知權利/欺騙性模仿/未授權外傳時停止並提合法替代；角色/素材資料限任務用途和已核准範圍。

### CP-REQ-23 / CP-AC-23 — 既有 Plugin 全功能及核准相容
- Deltas: D-01–D-08；Modules: CP-IM01–08；既有關聯: REQ-001–028；SW-REQ 原義；1.0.5 stage rules。
- Requirement: 保留 Quick、Professional/SW-01、故事創作、Bible/inspirational、非敘事音樂、Director Bundle、既有正典/L1–L3、R5/R6/rough/final/publication。新模式不得繞過原 gate。
- Acceptance: 既有原測試 T-01–22、AC-01–19、SW-01 與 1.0.5 階段保護回歸；不變行為仍有相應回歸證據；不以舊歷史測試作本次實測。

### CP-REQ-24 / CP-AC-24 — 增量基準與實作治理
- Deltas: D-01–D-08；Modules: 跨切／交接；既有關聯: REQ-019/027/028；E2 基準。
- Requirement: 以 Owner 上傳的實際 1.0.5 ZIP 及 113 成員雜湊作工作基準，實作前核對、保留原 identity、原 audience、無關資產與專業資料；變更清冊/回歸。
- Acceptance: 基準不符先重評；Builder 提新增/修改/保留清單及理由、版本和測試證據；不重建插件、不得預先指定 Skill 架構。

**完整影片驗收規則：** 核心品質依已核准原文、目標語言自然度、嘴型同步、語義表演及單片角色一致性，須有相關實際影音及可靠人類聽看。逐項 PASS/FAIL/NOT VERIFIED（不適用另說明），不能以總分掩蓋重大缺陷。所有核心均可接受且無關鍵未驗項，才得提交 G7；Owner 的 qualitative Good/Match 如適用可成為明確回審證據，記原評語不杜撰數字。非核心差異（如當次指定解析度）僅可在透明說明後重新明確核准修訂需求，記證據與實際結果，不報原規格 PASS。完成結果必須是實際、完整可播放且已連到相關批准版次的影片；最終為 Owner 的具體成片接受，不等於公開發佈。

## 19. Representative tests｜需求驗收與測試策略
下列 37 案例全部 EXPECTED／NOT VERIFIED：原 20 新功能＋8 回歸維持，新增 9 組 Knowledge Consultation Audit 測試（CP-T21–29 = KC-T01–09）。矩陣各列有 REQ/AC、preconditions、input、steps、observable result、target layer、evidence state、result、limits。
| ID | 測試 | 需求關聯 |
|---|---|---|
| CP-T01 | 獨立禱告 R01 類型 | 01, 02, 06, 07, 08, 09 |
| CP-T02 | 原創角色候選與造型批准 | 03, 04, 05, 21 |
| CP-T03 | 照片路徑正向及未授權負向 | 03, 04, 05, 13, 22 |
| CP-T04 | 沿用既有角色及乾淨整合 | 01, 03, 04, 05, 19, 23 |
| CP-T05 | 文字概念與實際參考圖區分 | 05, 13, 16, 17 |
| CP-T06 | 原文／非口播分離及改詞負例 | 02, 06, 07, 19 |
| CP-T07 | 批准繞過與來源改版 | 02, 05, 08, 13, 18, 19 |
| CP-T08 | L1-only 可攜交接與缺素材 | 08, 09, 15, 19 |
| CP-T09 | 目標能力未知與重要降級 | 10, 11, 15 |
| CP-T10 | 小樣決策、明確略過與新預算 | 08, 12, 13 |
| CP-T11 | 外部 handoff 與無直接工具 | 09, 10, 13, 14, 15 |
| CP-T12 | 狀態未知、費用變動與重試 | 10, 11, 13, 14, 20 |
| CP-T13 | 完整真實成片客觀驗收 | 14, 16, 17 |
| CP-T14 | 聲畫品質缺證據及重大不符合 | 02, 16, 17, 18 |
| CP-T15 | 最終核准與禁止自動發布 | 08, 17, 18, 22 |
| CP-T16 | 完整行為 E7 端到端（CapCut 候選） | 01, 02, 04, 05, 06, 07, 08, 09, 10, 12, 13, 14, 15, 16, 17, 18 |
| CP-T17 | 停續、使用者撤回、部分交付 | 19, 20, 22 |
| CP-T18 | 參考資料實際查閱與能力分離 | 06, 09, 10, 17, 21 |
| CP-T19 | 隱私、權利與使用上限 | 03, 13, 22 |
| CP-T20 | 精確角色與文本關聯、風格變更 | 04, 05, 06, 09, 11, 19 |
| CP-R01 | 基準 ZIP、identity 與 delta 核對 | 23, 24 |
| CP-R02 | Quick Storyboard / narrative legacy | 01, 23 |
| CP-R03 | Professional / SW-01 P7/P8 回歸 | 01, 08, 19, 23 |
| CP-R04 | 既有 canonical／L1/L2 多目標／L3 fallback | 09, 10, 11, 14, 15, 23 |
| CP-R05 | R5 R6 rough final publication 階段 | 08, 18, 19, 23 |
| CP-R06 | 原 reference consultation 與 guard/helper | 21, 23, 24 |
| CP-R07 | 既有非敘事音樂及電影敘事不退化 | 01, 23 |
| CP-R08 | 既有故事身份、素材版本與核准污染 | 04, 08, 19, 23, 24 |
| CP-T21 | KC-T01 正向原文／語義 | 02, 06, 07, 21 |
| CP-T22 | KC-T02 三種造型 | 03, 04, 05, 21 |
| CP-T23 | KC-T03 外部角色圖 | 03, 05, 13, 21, 22 |
| CP-T24 | KC-T04 Level 5 衝突及視聽 | 06, 17, 21 |
| CP-T25 | KC-T05 L1/L2 知識/未知能力 | 09, 10, 11, 21 |
| CP-T26 | KC-T06 缺 RM/錯 alias | 06, 21, 23 |
| CP-T27 | KC-T07 resume/版次/未知 job | 19, 20, 21 |
| CP-T28 | KC-T08 實際回審/局部路由 | 01, 08, 16, 17, 18, 21 |
| CP-T29 | KC-T09 legacy 知識及 gate 回歸 | 21, 23, 24 |

測試分層：靜態驗證設計一致性、ZIP 基準與 artifact schema/manifest；候選插件安裝後對話行為／守門／負例；實際 target 的端到端新影片及 owner 驗收；舊完整測試矩陣 REQ-001–028、AC-01–19、T-01–22、SW-REQ 及相應 regression 仍須依基準既有要求執行，8 組代表性新增回歸不取代整套既有測試。原歷史 19/19 靜態/guard 報告不是新候選 runtime 的證據。測試 PASS 需實際證據；未具測試環境、付費/素材授權或能力時記 BLOCKED/NOT VERIFIED，不宣稱通過。CP-T16 必須使用實際候選插件新端到端結果與真人回審，E0 不替代。E4 不授權任何費用、上傳、安裝或公開操作。

## 20. Separated decisions, assumptions, recommendations and unresolved issues｜決策邊界

確認的範圍是 E0 研究可行性及限制、E1 方案 C 首期 MVA、E2 實際 ZIP、E3 精確行為契約及 E4 Audit/三份知識設計方向。E4 v0.2 規格、Knowledge A/B/C 全文、路由 amendment 與測試待整版 Owner 核准。參見文末五個決策區。基準原件內部歷史標記不重新改寫。候選插件實施架構及具體版本號屬 Builder 建議及 Owner 批准；不要將兩個插件合併或新建替代。首期不使用任何固定廠商本身作硬性 runtime 依賴。未知權利、當前服務能力、費率、實扣、量化效能及跨片一致性不能當已確認；實際事項需在相應 action/verification gate 解決，不能以設計核准取代。

## 21. Implementation Workbench handoff｜後續 E5 交接規格

本 E4 僅設計規格與驗收 draft。**Owner 明確核准本版及全部六份伴隨檔案後**，進入 E5 Delta Handoff Package；不是已授權立即實作。E5 應整理：核准原件及核准紀錄/確切 hashes；實際 1.0.5 基準 ZIP 與 E2 manifest/impact；D-01–08、E3 全契約/JSON、E4 v0.2 本規格＋更新 Workflow Blueprint、RTM、Reference Map、三份經核准的 Knowledge Markdown 及 Audit；原有 requirements/test/reference/guard/engine preservation 及差異比對要求；已知 E0 證據及未驗；Builder 執行提示與受控 acceptance/test/回歸、rollback 與版本差異報告要求。E5 只提供 Owner 授權的私人範圍；不帶無必要人物照片/影片/聲音或另行分發不明權利素材。

Builder 先確認實作目標確為同一 plugin identity、同一完整 1.0.5 基準；若差異重大先提影響與核准。以最小必要改動增加能力；依需求自行決定 skill/route/instruction/resource/helper/runtime 分工、檔案組織、適配及儲存方法，提出可追溯變更計畫供批准，非 E4 指定數目、名稱、路徑、API、架構。若需改既有 engine/guard 或 RM，須說明必要性、精確影響、權利及回歸證據；無必要則保留。回交 candidate ZIP、實際差異/內容 manifests、證據、已知 gap、安裝/版本遷移與 rollback 方法；獨立測試階段再評估 runtime、真實成片及舊功能回歸。發行、覆蓋安裝、外部作業或費用需各自明確核准。未來版本號由 Builder 規劃與 Owner 決定，不在 E4 批准。E5 本身這一回合未製作。

---

# Decision blocks｜E4 核准台帳

## Requirements（本版待核准）

R-E4-01：CP-REQ-01–24、CP-AC-01–24 全部規定見 §18/矩陣；CP-T01–29、CP-R01–08 作代表性計畫另保留完整 baseline regression。Owner 核准本版才凍結；無新 runtime 實證。

## Confirmed decisions（已核准，不需重問）

- E0-DEC-01（Owner）：接受 R01 技術研究結果、720p 及待驗項；證據 E0 Owner Evidence Update v0.2。不是全面 runtime 驗證。
- E1-DEC-01（Owner）：方案 C，單一角色造型＋獨立影片 MVA，三途徑、Profile、造型核准；證據 E1 v0.2 Approved 與核准訊息。
- E2-DEC-01（Owner）：實際 1.0.5 ZIP 基準及條件式 E3 授權，無阻擋差異已確認；E2 v0.2 manifest、E3 §0。
- E3-DEC-01（Owner）：E3 v0.1 八項契約、WF-CP01、UIP、G1–G7 及 legacy protection；證據上文核准原話與兩份 hash。
- E4-DEC-01（Owner）：核准 Knowledge Consultation Audit v0.1、三份專業知識設計方向及 E4.1 修訂工作；確切原話見 §1。
- E4-DEC-02：本版 7 份檔案（含 WF 路由 amendment 與三份新知識全文）為待審草案；Owner 尚未核准整版、未要求 E5 或直接實作。

## Assumptions（可驗、非新批准）

| ID | 假設 | 驗證/影響 |
|---|---|---|
| AS-01 | 以 Owner 上傳的 1.0.5 ZIP 代表後續 target 的基準 | Builder 必先比實際目標 hash；不符則阻擋變更 |
| AS-02 | Provider-neutral，CapCut/Codex 為優先實證候選而非唯一必需 | 實際當前能力、額度、權限、授權與結果驗證之前不得承諾執行 |
| AS-03 | 私人增量交接是安全預設，不假定公開分發 | Owner 日後明確分發範圍、核查 rights；不阻礙私有設計 |
| AS-04 | R01 只供研究與測試案例、720p 只該片接受 | Candidate 真正影片重新按當次批准驗收 |
| AS-05 | 已有 reference 依舊 route 原樣保留；新增三份專案原創 draft，不新引外部第三方 RM | Builder 實核 reference source binding 與合法性，CP-T18/CP-R06 |

## Recommendations（待本版 Owner 核准）

| ID | 建議 | 理由及取捨 |
|---|---|---|
| REC-01 | 核准 E4 v0.2 七份交付、24 REQ/AC、37 代表性測試 | 保持一組可追溯驗收基準；舊完整回歸不縮減 |
| REC-02 | 首期優先小樣，但可明確略過且完整片重新授權 | 降風險及成本，不強迫每次先付費小樣 |
| REC-03 | 目標能力不夠則保守 L1/L2、特別保留 Codex 外部交接 | 確保可用成果；不稱成片 |
| REC-04 | 核准後 E5 由 Builder 評估最小增量及 candidate 版本 | 防止重建、保留原插件；架構不在本階段鎖死 |
| REC-05 | E7 實際候選端到端媒體、真人回審＋完整 baseline regression | 區分 E0 技術研究、靜態設計與產品驗證 |

## Unresolved questions（待驗、不得默認為真）

| ID | 問題 / Owner | 何時阻擋及證據 |
|---|---|---|
| U-01 | 目標提供者當前模式、照片/語音參考、角色/語義控制及費率；Builder/Owner | 阻擋相關實際製作，E5 不固定；P5/P6 查當期能力、費用及上傳授權 |
| U-02 | 跨片身份/聲線及精確情緒、音素級同步量測；Owner/Builder | 不屬首期必達技術保證；未證實不能宣稱；如未來需要另立需求及驗證 |
| U-03 | 目標實際解析度/時長與費用、實際 job lineage；Owner/Builder | R01 720p 僅當次研究接受、實扣未證；candidate 實片按當次要求、job evidence 與真人驗收 |
| U-04 | 既有 RM 第三方權利、公開再分發/衍生範圍；Owner | 不阻礙私人設計；新增改作、分發/公開前查明權利；不推定 blanket permission |
| U-05 | 候選版本號、架構與實作途徑；Builder/Owner | E5/實作前先提出 plan 及 Owner 確認；E4 尚無安裝/改動 |
| U-06 | Candidate 實際 runtime 行為、完整既有 regression、E7 人類影音評核；Builder/Owner | 必須候選環境及實際證據；E4 不能當 PASS |
| U-07 | E4 Owner 全版核准；Owner | **阻擋 E5**；核准七份文件（含三份知識全文與 workflow amendment）或要求修改。 |

## E4.1 Audit closure（設計文件修訂已完成；runtime 未驗證）
| Audit | v0.2 修正 | Design status |
|---|---|---|
| KC-01 | 恢復 P01/P05 的 IM03，K-PERF + Usage Map | 靜態修訂 |
| KC-02 | CHAR_ASSET 及 local 等價狀態 K-CHAR-ACTION P03/P04/P05，權利、外傳、費用另核 | 靜態修訂 |
| KC-03 | K-CREATIVE、C06 有口播即設計觸發、C08 風格、其餘對應觸發 | 靜態修訂 |
| KC-04 | C01/C06 Level 5 優先序、C07 非口播與 stable ID/舊 alias | 靜態修訂；既有原檔不改 |
| KC-05 | 96-state workflow 每 state group、10 groups/51 distinct uses、CP-REQ21 強化、九組新測試 | 靜態修訂；候選真實讀取未驗 |
| KC-06 | 三份原創 Knowledge A/B/C 含原則、方法、案例、rubric 及專業限制 | 全文 draft 待核准 |
| KC-07 | character-only/review-only 封閉支線，不能到完整生成/END_ACCEPTED | 候選 amendment 待核准；靜態 no-bypass |
Owner 下一決策：核准 E4 Delta Plugin Design Specification v0.2、Workflow Blueprint v0.2、Requirement Acceptance Test Matrix v0.2、Reference Material Evaluation & Usage Map v0.2 與三份 E4.1 Knowledge v0.1 全文，再進 E5 Delta Handoff Package for Plugin Builder。未批准不自動前進。
