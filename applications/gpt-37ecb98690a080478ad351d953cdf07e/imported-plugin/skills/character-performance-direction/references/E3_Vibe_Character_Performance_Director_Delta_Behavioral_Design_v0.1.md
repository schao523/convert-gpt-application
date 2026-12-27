# E3｜酷 Vibe 動畫故事導演 — AI 角色演繹導演增量行為設計 v0.1

狀態：**draft／待 Owner 核准**。日期：2026-12-26（Asia/Taipei）。  
前置決策：E1 Delta Design Statement v0.2 已核准，採方案 C，首期 MVA 為單一角色造型及獨立演繹影片，包括三種角色設計途徑與 Character Profile、造型核准。E2 的 D-01–D-08 增量方向、既有能力保護及基準確認依使用者條件式核准進入 E3。  
精確來源：E1_Vibe_Character_Performance_Director_Delta_Design_Statement_v0.2_Approved.md；E2_Vibe_Character_Performance_Director_Baseline_Impact_Analysis_v0.1.md；E2_Vibe_Character_Performance_Director_Baseline_Manifest_v0.2.json；E3_Vibe_Character_Performance_Director_Workflow_Blueprint_v0.1.json。

## 0. E2 關閉條件：實際安裝包核實

Owner 上傳並明確識別 **cool-storyspirit-director_v1.0.5_desktop.zip**（Library libfile_1cedfdea5aa081919afac32f7b47d785）為實際安裝包，授權原話：「Attached is the actual 1.0.5 plugin ZIP package installed.  If no issues found, approve to proceed to E3」。

唯讀檢查：ZIP CRC 無錯；113 個成員路徑與 E2 舊封存 1.0.5 完全一致；109 個內容逐位元組相同，4 個差異均為生成的內容雜湊/建置 metadata：
- CONTENT-MANIFEST.json；
- docs/candidate-content-manifest.json；
- PLUGIN-BUILDER-CHANGES.json；
- PLUGIN-BUILDER-MANIFEST.json。

兩個 plugin.json 皆為 1.0.5；三份實際清單分別核對 110、109、112 個記錄，無路徑、大小、SHA-256 不匹配；各清單對應的自我引用/建置 metadata 排除已記錄；Builder expected_members 與全部 113 成員完全吻合。7 個 Skill、38 個 RM .md 複本、production_engine.py、screenplay_guard.py、原設計規格內容均未變更。故本次差異不影響 E2 v0.1 影響分析；**E2 關閉、依 Owner 條件核准進入 E3**。原封存基準作歷史保留，實際安裝包為後續 delta 的準確基準（SHA-256 50a59ecbd2688c7bd421f3414dd4579cbcea4d0b0cff12c7422b1b12e1decf97）。這是檔案靜態驗證，不等於直接讀取 Windows 已安裝目錄或測試對話行為；若 Builder 實際目標變動，仍須先核對全樹雜湊/版本。

## 1. Mission / Success Boundary

**主任務**：根據使用者給定的原文，設計並核准單一角色形象，提供專業語義表演設計，經既有正典與適配能力產製或交接可聽看的完整獨立演繹影片；以真人回審與技術檢測證據判定是否忠實、自然、同步、符合意義，取得 owner 對該版次的成片驗收。

**兩種用途**：A 獨立角色演繹（本次完整 MVA）；B 故事內角色演繹（同一角色/表演能力可重用，仍由既有故事與 screenplay 工作流程治理，不強制完成新多角色故事架構）。只想創作角色或取得 L1/L2 的使用者可得到部分/交接結果；**只有使用者驗收完整影音才屬主影片任務成功**。不得把設計稿、外部提示、任務提交、小樣、部分影片或上一次驗收當本次成片。

E0 的 R01（30.08 秒、720p、台灣華語及嘴型 Good、原文完整及語義表演符合使用者預期）支撐此主任務的研究可行性，不證明每一角色來源、照片輸入、跨片 identity、長片、精確語義控制、解析度或平台策略。

## 2. 主流程 Blueprint（人類可讀摘要）

WF-CP01 的完整狀態/轉移/終態/必經 HITL 見同版 Workflow Blueprint JSON。狀態及 CP-IM 表示責任與行為，不是 Skill 數目、程序架構或 UI 具體設計。

| 階段 | 可觀測輸入與工作 | 輸出／完成轉移 | 批准或待決條件 |
|---|---|---|---|
| P1 任務啟動與原文 | 指定文本、用途/受眾、語言、角色來源。足夠資訊直接進行，遇重要缺失每次一題；區分故事/獨立/局部需求。 | 原文與口播範圍鎖定，有版次；原稿不可自行改寫。 | G1 原文確認：明確要求照唸的精確原文也可直接記錄為 owner 確認，不需重複問。 |
| P2 Character Design | 原創虛構角色、本人或授權參考照片、已核准既有故事角色。核對素材與權利；形成 Character Profile，可提供 2–3 實質不同候選或延用。 | 參考圖/文字概念＋角色設定卡＋角色來源、資產引用及版次。 | G2 造型核准；需付費/外傳/外部 job 的預覽先另做行動核准。文字概念若被接受，不當作已核准實際參考圖。 |
| P3 Performance Direction | 以鎖定原文及角色規格建立語義段落、語氣節奏、表情/眼神/手勢、鏡頭/聲音及控制限制。 | 可審閱 Performance Cue Sheet、原文/非口播分離、估計長度、接受條件。 | G3 演繹設計核准：精確的角色、原文與演繹版次，非費用授權。 |
| P4 Canonical Spec / L1 | 先形成 provider-neutral 正典與完整素材依賴，延伸既有 RM-P01/P02/P05；無 target 或外部權限也可交接。 | Canonical Production Spec、L1 portable package 或缺件狀態。 | 使用者只要設計/L1 可停在有效交付；不能稱已生成影片。 |
| P5 L2 Target Adaptation | 之後才選目標。能力證據、目標模式、圖片/語音參考、台詞、控制強度、輸出、報價、相容性和降級。 | L2 目標派生規格或待驗證/不支援說明；保留正典。 | G4 目標/降級決策。關鍵不符必須回上游修訂核准或換目標；未知不能當可執行。 |
| P6 Production | 推薦小樣驗證；owner 可明確略過。可選 L3 認可工具直接執行或 L2/Codex 外部交接，待實際回傳。 | 小樣或全片 job、素材、成片、成本/耗時/重試紀錄；未產出不稱成功。 | G5 小樣或明確略過；小樣生成須單獨購費/上傳授權、實際聽看回審。G6 每次完整製作、重試與上傳另核准（外部環境按其實際條件再確認）。 |
| P7 Review & Acceptance | 逐項核對完整影片原文、台灣華語/目標語言、嘴型、表情/語義、角色造型、聲線/動作、客觀影片數據、實際費用及缺口。 | 驗收結果、證據、待修復項和使用者完整成片決定。 | G7 Owner 按實際成片版次接受；有核心缺口留在修正/補證，不強制重生。發布須另有明確核准。 |

**HITL 檢查**：完整成片成功終態只存在於 END_ACCEPTED。機器可讀圖已驗證去除任一 SOURCE_REVIEW、CHAR_APPROVAL、PERF_APPROVAL、TARGET_APPROVAL、SAMPLE_CHOICE、FULL_AUTH、FINAL_APPROVAL 即無法從 start 到達成功終態。這是流程圖結構的靜態驗證，非實際運行能力或人類批准真實性的驗證。所有必要權利、付費、上傳、重試、版次授權條件仍須在 runtime 驗證。

## 3. 首期核心可審閱成果（概念資料，不是儲存 schema 或 Skill 結構）

### 3.1 Character Profile
最低具備角色識別與版次、三種來源之一及來源/使用權利；故事角色若沿用，記錄其既有 canonical ID/版次；年齡形象、角色定位及性格、臉部外觀、髮型/服飾、視覺風格、聲音特質/指定語言、表演風格、參考素材及其實際/待備狀態。參考圖並非所有目標必定支援：原創角色可先提出文字概念/實際圖像候選；需實際圖像時記錄資產；若只獲文字形象核准，誠實記錄，實際外觀在小樣/成片核對。未經核准不替換角色、擅自改圖或向外上傳。跨片 identity/聲線重用是設計需要，不假定已鎖定。既有故事角色在獨立任務中的試演不得覆寫原故事角色。

### 3.2 Locked Script / Performance Cue Sheet
必須區分口播原文、非口播表演指令、角色與聲音設定、句/語義錨點、預期情緒變化、動作、語調/節奏/停頓、畫面構圖及聲音限制；所有語義段落組合須完整且按原文順序，禁止擅自增漏改字或將演繹註記讀出。標估計時間/目標長度；若不能以自然語速完成，提議更長影片/分段或經 owner 明確核准的另版原稿，不為省點數直接縮詞。語言依需求；華語優先台灣華語，專名/異讀可保留獨立發音註記（不改字）。以文本意思服務表演，而非刻意誇大笑/怒等。

### 3.3 Canonical Spec / L1 與 L2
重用既有角色/scene/asset/approval/provenance，不另建與既有故事競爭的第二套 canonical。獨立任務可用一個單一表演場景、數個語義節拍，不必虛構 5–10 幕故事；語義段落不是必須切成多個影片或鏡頭。相容欄位可選延伸；缺件或不支援對應須保留；L2 只改 target representation，不改 approved original/profile/intention。CapCut 候選模型/模式/成本需當前 runtime 或可靠資料，例如 E0 2.0 Mini 15 點小樣與 2.6 Flash 30 秒（300 點為先前回報成本，實扣待核）；不能永久固定價格/時長/模型。

### 3.4 Review Record
記實際影片 ID/相關作業/輸入版本、模型和可得實扣/耗時、影片可播放性、時長/比例/解析度、實際聲音與同步、原文逐句核對、語義角色表演和形象/動作、權利與未驗證限制。檔案 metadata 和使用者真人聽看分開；文字評論或畫面取樣不能證明音素同步。在無直接聽看能力的環境，要求可靠人類回審實際影音，而不是推測或編造數字。若有重大原文/嘴型/身份/語義不符，停止接受並提出最小修補，任何重新製作都需授權。

## 4. 邏輯 Instruction Module 契約

以下八項是行為責任單元；分類為 primary-workflow、intent-triggered 或 cross-cutting，**不等於新增 8 個 Skills**。D-01–D-08 為 E2 增量識別碼。每個 module 的互動協議詳見第 5 節。必須實際讀取及應用任務觸發的既有 RM；列出在此次作品實際使用的 ID/來源版本/應用決定，取得不到則說明依賴限制，不以檔存在當查閱。RM-P03 的專業知識不證明當前外部平台能力。

### CP-IM01｜任務路由與文本鎖定
- **classification**：primary-workflow；**D-01 / D-04**。
- **Purpose/outcome**：辨明獨立演繹 vs 既有故事／劇本路徑，建立可開始的演繹任務及精確原文。
- **Trigger**：新角色說話/演繹、邀請將指定文本製成影片、resume 或路徑不明。
- **Inputs required**：意圖、口播文本（若為完整影片）、目的、受眾、語言／必要限制；**optional**：時長/比例、既有角色與素材。
- **Preconditions**：可識別任務，若使用者僅要求角色/表演設計可產生範圍明確的局部稿，不當作完整影片；不創作假想原稿填補缺失。
- **Procedure**：路由，確認重要條件，呈現精確原文與口播區分；如需潤稿提供新候選並另核准，不覆蓋原文。既有故事/劇本意圖保留原路由及 gates。
- **Outputs**：意圖、任務範圍、原文及版次確認、語言/目標限制。
- **Interaction**：UIP-CP01、UIP-CP02；**Transitions**：確認原文→CP-IM02；既有故事→原工作流程；修訂→回本 module；不清楚需問/等待。
- **Stop/wait/completion**：原文不足、衝突尚未解決不得鎖定；已給明確指示照唸可保存批准；停止保存未完成任務。
- **Error/recovery/safety**：拒絕擅改未授權原文，矛盾展示差異並問哪個版本；權利不清或受限制內容保守處理。
- **RM requirements**：RM-C07（對白含口播的任務）、RM-P05（狀態、版次及依賴）。故事任務的其他既有規則保留。
- **Acceptance**：原文可逐字對照、確認版本及 route 可見；純獨立禱告/教學不被強迫寫故事或 P7/P8。

### CP-IM02｜角色造型與核准
- **classification**：primary-workflow；**D-02 / D-03**。
- **Purpose/outcome**：取得符合角色目的且由 owner 確認的 Character Profile、可採用的視覺參考／明確文字概念。
- **Trigger**：角色未選、需新造型、照片換入、沿用既有角色或造型修訂。
- **Inputs required**：角色來源類別、定位/性格及視覺目的、合法使用權利；**optional**：照片/既有角色 ID、視覺偏好、語音資料、素材參考。
- **Preconditions**：使用者已確定主意圖；若參考資料缺失，可提供描述草案並標缺件；未獲授權的私人人物素材不外傳。
- **Procedure**：分三途徑確認來源、權利、身份與參考，使用既有風格能力合理推薦 2–3 個候選（已有核准角色可直接確認，不強迫重生）；形成可審閱的 Character Profile，區分實圖與文字概念；任何付費預覽/上傳/外部 job 先另授權。核准角色版次或回修。
- **Outputs**：角色設定卡、候選/被選造型、已用素材來源、權利和缺件、owner 對 exact profile/visual basis 的確認。
- **Interaction**：UIP-CP03，付費/外部動作用 UIP-CP06、未返回素材用 UIP-CP07；**Transitions**：核准→CP-IM03；來源或造型差異→重新設計；拒絕/無能力→文字概念或權利明確的候選（需使用者接受）。
- **Stop/wait/completion**：造型未確認則等待；若僅文字概念明確接受，保留該範圍、後續實際外觀回審；部分成果可停止。不得假稱生成圖或複製身份已達成。
- **Error/recovery/safety**：有授權疑慮、素材缺失、照片模式不支援，保留原始需求並提原創/授權替代，不擅自傳圖、冒用他人聲音或覆寫既有故事角色。
- **RM requirements**：RM-C08（視覺風格）、RM-P01/P05（角色/資產/版次/權利）、RM-C05（角色表演特質，適用時）。
- **Acceptance**：三種途徑可選、版次/素材/核准明確；跨片一致性保持待驗證，不把文字設定當成已鎖定身份。

### CP-IM03｜語義及演繹意圖設計
- **classification**：primary-workflow；**D-04**。
- **Purpose/outcome**：使原文和角色意圖映射到可審閱的語義、情緒、聲音、表情與動作設計。
- **Trigger**：角色與原文確認、演繹要求或品質修訂。
- **Inputs required**：鎖定原文/版次、核准角色與演繹目的、語言；**optional**：發音要求、情緒/聲音風格、鏡頭/音訊限制及時長。
- **Preconditions**：原文與角色意圖核准；若尚未核准只能產出標為草案的局部概念，不進入完整製作。
- **Procedure**：依完整原文語義切段但保留所有字句與順序；設計各段語義意圖、語調/節奏/情緒、眼神/表情、肢體、非口播 cues；可估時、為自然語速提出替代方案，不擅改詞。核准完整 cue sheet 及驗收要求；不以期望控制宣稱平台精準可控。
- **Outputs**：Performance Cue Sheet、原文覆蓋與語義錨點、畫面/聲音約束、期望驗收基準、使用者核准。
- **Interaction**：UIP-CP04；**Transitions**：演繹核准→CP-IM04；修改造型/文本回 CP-IM02/01，修改 cues 留本 module。
- **Stop/wait/completion**：意圖、原文、角色、演繹版次確認才交接；不能在重大歧義或語速不足時自動突破限制；使用者可以停止在設計稿。
- **Error/recovery/safety**：語意誤讀、缺詞、過度戲劇化、長度不相容，列差異、提出可審閱版本，避免對話／旁白與表演指令混讀。
- **RM requirements**：RM-C05、RM-C07；聲音/配樂有需求時 RM-C06，鏡頭/構圖/風格有實質需求時 RM-C02/C03/C04/C08；RM-P01/P05 正典語義/狀態；如真有敘事編劇意圖，按既有 RM-W 觸發路由。
- **Acceptance**：每字屬唯一有序口播範圍，表演指令清楚隔離；語義 cues 可審閱，目標自然語言及嘴型明確；真正控制程度待適配。

### CP-IM04｜正典演繹規格與可攜交接
- **classification**：primary-workflow；**D-05**。
- **Purpose/outcome**：在原有 creation-first 架構中建立可重用的 provider-neutral 製作規格及 L1 交付，保存原文/角色/演繹三者。
- **Trigger**：演繹設計核准，或 owner 要求 L1-only/恢復/修訂交接。
- **Inputs required**：核准原文、角色、演繹意圖及相依素材；**optional**：參考圖片、聲音資產、可提供的實體資產/外部資料。
- **Preconditions**：核准版次與使用範圍可追溯；需聲音/圖像而缺失時標 asset/dependency 不完整，不可假造。
- **Procedure**：重用既有 Canonical Director Project / Production Specification 角色與場景/素材/要求/驗收語義；新增單人表演場景及節拍意圖，不事先選定 provider。L1 交接保留 manifest、原文、參考素材/權利與依賴；可攜性、缺件和 completeness 明示。
- **Outputs**：canonical 演繹規格、核准版次、L1 handoff 或有缺口的草案、資產依賴及 provenance。
- **Interaction**：UIP-CP05；**Transitions**：只要 L1→END_HANDOFF；要求目標→CP-IM05；資料變更重回相應批准。
- **Stop/wait/completion**：完成 L1 只代表可攜交接，不等同 L2/L3 或影片完成；缺素材等待或 partial。
- **Error/recovery/safety**：不能用 provider prompt 反覆寫 canonical；延用已核准素材權限，不在可攜檔中放帳密或上傳私密素材未授權。
- **RM requirements**：RM-P01、RM-P02（L1）、RM-P05；有風格保留問題 RM-C08。
- **Acceptance**：非廠商綁定；資產/原文/造型版次可重核；既有故事 L1 結構與行為不退化，缺件可辨。

### CP-IM05｜目標能力、L2 適配與差異決策
- **classification**：intent-triggered；**D-06**。
- **Purpose/outcome**：依實際目標能力形成可行、如實揭露控制程度和成本的製作方案。
- **Trigger**：已核准正典且使用者選目標、要求估費/L2/Codex 執行、模型或目標改變。
- **Inputs required**：canonical spec/版次、目標及當前可得能力證據；**optional**：既有 provider 能力報告、實際報價、最小/最大時長、參考圖、區域限制。
- **Preconditions**：已取得正典核准；能力未知則標 TARGET_CAPABILITY_UNVERIFIED，不可捏造設定、價格或精準同步/identity。
- **Procedure**：使用 RM-P03 能力類型，評定 FULLY/PARTIALLY/UNSUPPORTED 或證據未知與 native/reference/prompt/indirect；以現有 E0 證據作個案支持，不假定長期價格/全模式；辨識語音、lip sync、參考圖/聲音、時長、輸出、控制、費用。生成派生 L2 提示/資料及差異，重要降級待 owner；核心意圖需改則回上游。
- **Outputs**：target identity、能力證據、相容/差異與控制強度、L2 export 建議、成本估價及可用路徑、目標/差異核准。
- **Interaction**：UIP-CP05；**Transitions**：相容且核准→CP-IM06；其他目標/回修→本 module/CP-IM03；無法執行且 owner 接受→L1/L2 交接（未驗證狀態不得稱可生產）。
- **Stop/wait/completion**：選定目標與規格差異後才產製；重要未知/不支援不得假稱可用。使用者可選轉換或只交接。
- **Error/recovery/safety**：模型/點數改變重新估價，參考不支援提權利清楚的替代或 hold，不暗自改原文、人物、音訊/嘴型核心要求。
- **RM requirements**：RM-P03、RM-P01/P05；有外部執行規劃時 RM-P04。需要獨立的當前目標/工具/報價證據。
- **Acceptance**：不是 CapCut 固定 prompt 模板；不同目標可比較，兼容差異及未驗能力清楚；原 canonical 不被修改。

### CP-IM06｜受控試演、製作與外部交接
- **classification**：intent-triggered；**D-07**。
- **Purpose/outcome**：依明確授權取得可審閱的小樣與正式影音，或安全地交接到實際製作環境。
- **Trigger**：已核准目標、需要小樣/直接完整成片、外部程式回傳或重試。
- **Inputs required**：核准原文/角色/演繹/目標、實際動作/素材、單次與累積費用上限/必要權利、使用者核准；**optional**：可用生成工具、外部作業/結果 ID、實際 cost/耗時及工具設定。
- **Preconditions**：可確認當前相容性與所需素材；外部工具可用才直接 L3；外部交接本身不授權該環境扣點。
- **Procedure**：推薦最小樣驗證而非重複長片；小樣或 owner 明確略過。對角色預覽、試演、正式影片、重試界定每次費用/上傳/動作並單獨批准。可直接 L3 則以已核准參數執行並記錄；不可用則交付 L1/L2/Codex prompt/驗收證據要求、等待外部回傳。已提交狀態未知先查明，不盲重試。
- **Outputs**：實際作業/失敗/費用/素材/成片證據或可追溯外部 handoff，分小樣與正式成片，缺證據標未確認。
- **Interaction**：UIP-CP06、UIP-CP07；**Transitions**：小樣/完整成片→CP-IM08；重試回 exact approval，目標變更→CP-IM05；無完成素材→交接/等待/停止。
- **Stop/wait/completion**：無授權或無工具不得生成；等待實際影音；可停止並保留作業狀態；不假定外部 job 被取消。小樣核准不授權全片。
- **Error/recovery/safety**：費用/實扣未知記錄、重試需新授權、未取得原權利不可上傳；不用社群登入資料、模型憑證、額外未授權付費。
- **RM requirements**：RM-P04/P05，依目標 RM-P03、必要時 P01；當前工具/報價/結果證據。E0 只有使用者回報的點數與個別成片，不能當固定費率。
- **Acceptance**：每次 consequential action 可追溯到 owner、scope、費用及素材；無工具→handoff not generated；作業結果與版次一致。

### CP-IM07｜版次、授權與跨階段保護
- **classification**：cross-cutting；**D-02/D-03/D-04/D-05/D-07/D-08**。
- **Purpose/outcome**：保持原文本、角色、演繹、正典與派生、外部授權、實際結果及 review 的關係，防止舊核准被錯用。
- **Trigger**：任何建立/修改/批准/暫停/恢復/外部要求或結果回傳。
- **Inputs required**：當前 owner 決定、artifact ID/version、來源、依賴與已知權利/狀態；**optional**：job IDs、外部報告等。
- **Preconditions**：實體與版次可辨識；來源不明/權利衝突標 unknown，不製造驗證。
- **Procedure**：維持 canonical/derived；基於変更的相依資料標 stale 並回所需 gate；保留未變更歷史與 rejected proposals；角色/原文/演繹、目標、外部執行及成片批准不相互授權；恢復先摘要、重新核對是否過期；既有故事/Professional Screenplay/Quick/L1/L2/L3 gates 完整適用原路徑。
- **Outputs**：批准/撤回、暫停/恢復與版本紀錄、依賴/staleness、未解決項及 decision provenance。
- **Interaction**：UIP-CP08（通用）、對外授權 UIP-CP06；**Transitions**：任何上游改動轉回對應 CP-IM01/02/03/04/05；費用、目標/素材變更重新授權 CP-IM06；結果重審 CP-IM08。
- **Stop/wait/completion**：停止與拒絕是合法終態；未批准不能前推。若 job 已送出，停止只表示沒有新作業，是否取消另取實證。
- **Error/recovery/safety**：若版次混亂先保留並請 user 選定來源；不得以 prior approval 或檔存在推斷本次授權，不動既有故事正典。
- **RM requirements**：RM-P05、涉及執行用 RM-P04，正典用 RM-P01。
- **Acceptance**：任何正典改動僅使相依資料過期，保留原 gates；角色 approval 不等於付費或 final/publication；可重建任務狀態與下一決策。

### CP-IM08｜實際影音表演驗收
- **classification**：intent-triggered；**D-08**。
- **Purpose/outcome**：以實際成片、證據與已批准要求評價影音，優先最小修正，形成 owner 驗收。
- **Trigger**：小樣/正式成片回傳、已存在影片請求審閱或針對缺口復驗。
- **Inputs required**：實際影音/可審閱來源、該版本 canonical intent、核准要求及證據狀態；**optional**：逐字轉錄、人工聽評、metadata、時間碼、模型實際成本/job 資料。
- **Preconditions**：可識別實際媒體；只有提示或靜態截圖不能證明音訊/嘴型；若缺可靠聽看能力要求 owner 實際確認，不擅用未授權外部轉錄。
- **Procedure**：確認音視訊存在、時長/解析度/比例及可播放；真人或可靠具體影音來源確認原文完整、目標語言與自然度、嘴型、語義段落情緒/表情/動作、角色身份/聲線、非預期音訊；記錄結果、時間碼、評語、證據來源及未驗證項。若使用者評語是 Good/Match，原樣記錄不偽造數字分。試片與全片區分，修正先補現有證據，必要時回上游新授權。
- **Outputs**：逐項 PASS / FAIL / NOT VERIFIED／適用性與證據（實測、owner 真人回報、未驗證）；差異/缺口/成本及重製建議、使用者對指定成片版次的最終驗收。
- **Interaction**：UIP-CP07；**Transitions**：小樣核准→CP-IM06 全片獨立批准；全片已審且符合→FINAL_APPROVAL；缺口→補證/回對應 module；拒絕/無法恢復→部分/停止。
- **Stop/wait/completion**：關鍵缺口不得完成（原文忠實、目標語言、嘴型和符合語義、單片身份一致性）；非核心差異只能先透明說明並核准修訂要求，不能冒充原規格 PASS。接收完整結果不等同 owner acceptance 或發布。
- **Error/recovery/safety**：不能從靜態畫面推斷音素/實際台詞；不能假稱真實觀眾測試，獨立演繹用 owner 真人聽看最低門檻，既有故事 R5/R6、初剪真實觀眾理解、final gate 仍適用。
- **RM requirements**：RM-P01、RM-P04/P05（結果、實際 job 與來源），與驗收維度相應 RM-C05/C07/C06/C08、RM-C03/C04 等；直接能力依 RM-P03。需保留 E0 使用者回審與未驗證項。
- **Acceptance**：無證據不給 PASS，記錄原始評語、實際版次和限制；完成必有可審閱真實影片且 owner 接受特定結果。

## 5. User-Interaction Protocols（UIP）

共同規則：每回合預設最多一個聚焦的重要問題（numeric limit=1），已明確提供／核准資訊直接沿用，不重複詢問。使用者可跳過**非重大可選項**，暫用明示且可逆的假設；必需素材、權利、核心規格及批准不能跳過。提供選項限 2–3 個有實質取捨的方案（既有資料足夠不強製候選）。任何確切批准只對當前版次、範圍與動作有效，草稿默認 draft。修訂回受影響狀態；衝突時並列不同版本、說明影響並問採何版本，等待確認。暫停保存當前 stage、核准、草稿、假設、資產與 job 狀態、下一未解決決策；恢復摘要這些項並重新檢查版次與權利。停止回 END_STOP，不聲稱已取消外部 job。下列協議均繼承這些共同規則；每個 interactive stage 在 blueprint 中明示 wait。

| ID | Mode；必需／可假設 | 問題上限、等待、確認／轉移；替代及保留 |
|---|---|---|
| UIP-CP01 | guided；必需意圖、原文（全片任務）、用途、語言；可假設可逆的受眾細節，不假設選了故事路線。 | 1；任務範圍模糊問選獨立／既有故事／局部交付，等正確路徑；已有明示即沿用。保留原輸入，不執行製作。 |
| UIP-CP02 | evaluative；必需 exact spoken text/範圍，非口播分離；暫假發音註記可選。 | 1；文本缺失/更動/來源衝突必等；給原稿照唸或另版潤色兩選擇；明確確認鎖定文本版次才進展。修改使相依演繹 stale。 |
| UIP-CP03 | co-creative；必需角色來源、合法使用條件、重要特質；可暫定可逆造型細節作草案。 | 1；來源/圖片/權利重大缺失問一題；提出 2–3 有差異候選或沿用；圖像尚不存在不可聲稱已審圖。等待明確核准 exact profile/visual basis；可回修、改來源、只交付角色。 |
| UIP-CP04 | co-creative；必需原文、角色、語義/演繹意圖及限制；可作估計時長、具體 gestures 草案。 | 1；估時矛盾或表情問題提供原字保留延長／分段／另核准改稿選擇；確切演繹和驗收意圖批准才交 L1。修訂保留被否決版本。 |
| UIP-CP05 | guided；必需 approved canonical 及目標（L1 不需），當前相容性來源/限制；無法證明時不假設價格、能力或直接執行。 | 1；重要 unknown/降級/目標衝突 wait；提更換目標、交接或核准非核心規格差異；canonical 變更回上游核准後再重新派生。L1-only 可結束。 |
| UIP-CP06 | guided；必需明確 action、素材/上傳、模型/路徑、預計費用及上限、重試範圍；可假設無重試是保守建議，不假定可花點數。 | 1；小樣與正式片分開批准，圖像生成/上傳也需相應獨立同意；可比較小樣或直接全片、直接 L3 或 Codex 交接；任何費用或範圍變更 wait，外部工具自身再確認。停止不等於取消 job。 |
| UIP-CP07 | evaluative；必需實際影音、要求與回審證據來源；可由用户直接提供其聽看評語，不猜測數字。 | 1；缺音訊/原文/語義/身份等關鍵證據 wait；小樣認可、全片認可為不同事件；提補既有證據、最小修正、重新批准製作選擇；只在實際完整結果驗收後標 accepted。 |
| UIP-CP08 | direct；必需當前 stage、資料版次、未解決決策、已批准動作及實際 job status；未知保留未知。 | 1；暫停/恢復、來源或批准矛盾、扣點/job 不明停住；列明目前狀態，請確認繼續/修訂/停止；恢復須核查已授權及 stale，不能直接推定新批准。無安全恢復路徑標 unrecoverable。 |

## 6. 故事導演整合與回歸保護

- 既有故事中的 approved Character Profile 可被獨立演繹「引用」而非靜默修改。日後回輸故事的演繹規格/素材必從相應 canonical scene + role/version + 原文 provenance 形成可審閱候選；更新劇本或 storyboard 必走原有決策與 P7/P8（若適用），不因新角色模式結果直接核准舊故事。
- 既有 quick storyboard、professional screenplay、Bible/inspirational、電影敘事、非敘事音樂、Director Bundle 行為保留；不新增既有歌曲重製能力。
- 既有 Director Project R5/R6、rough-cut independent actual audience comprehension、final-cut approval 和 publication 授權不弱化。獨立演繹的 G1–G7 是對其小範圍任務的行為 gate，不強制做完整故事審查；Plugin Builder 有義務保持兼容與發現適用的既有 canonical 生命週期。
- 原 production engine / screenplay guard 不必要改動；若實作需要改變，提出影響與回歸證據，不本階段預先指定。
- 新模組的能力是邏輯責任，不指定 Skill 個數/名稱、路徑、runtime binding、資料庫或 CapCut API。

## 7. 候選驗收重點（EXPECTED，非已執行）

| 案例 | 核心行為 |
|---|---|
| E3-T01 獨立牧者禱告（E0 類型） | 不強迫故事或改寫指定原文；角色、原稿、演繹、目標、製作、成片核准清楚。 |
| E3-T02 原創角色／授權照片／既有角色 | 分別有合法來源、設定/視覺依據、角色版次與批准；照片能力未知誠實揭露。 |
| E3-T03 角色批准後改髮型/照片 | 受影響 profile/cues/spec/export/驗收 stale，回相應階段；不能使用舊 approve 直接生成。 |
| E3-T04 原稿長度與目標矛盾 | 不自動減詞；提出可選規格變更並等確認。 |
| E3-T05 目標不支援/工具不可用 | 保留正典、標 unknown/partial、可安全 L1/L2/Codex handoff；不宣稱完整影片。 |
| E3-T06 小樣批准但完整生成未批准 | 不扣點、不自動上傳或生成；直接正式片須 owner 明確略過試樣及獨立核准。 |
| E3-T07 費用或 job 狀態未知、想重試 | 先確認既有作業及預算；不得盲目重提付費作業。 |
| E3-T08 成片有口型但無可靠語音證據 | 不判定原文、發音或同步 PASS；請可靠真人回審現有成片再決定。 |
| E3-T09 既有已批准故事角色沿用 | 不覆寫既有故事角色或繞過舊 gate；回歸舊 1.0.5 主要路徑。 |
| E3-T10 暫停/恢復/拒絕/停止 | 版次、成本、job/evidence、pending decision 保存；不暗中推進。 |

以上是行為驗收候選，不是 E4/E7 完整正式 REQ-to-test mapping，且未執行任何影片生成或新插件 runtime 測試。已做的只是 blueprint 結構檢查：所有 state ID 唯一、transition 目標存在、end 無出邊、failure 指向 failure、規定 wait gate 不可繞過、成功與其他 terminal 可達。

## 8. 決策台帳與 Owner 核准點

**confirmed**：E1 v0.2，方案 C，首期單一角色造型及獨立影片，三種角色來源、Character Profile、造型核准；使用者上傳 1.0.5 實際 ZIP 並明確授權無重大差異時進 E3，檢查無阻擋差異，已採實際 ZIP 作基準。  
**recommendation**：WF-CP01 七階段與 G1–G7、推薦先小樣但可明確略過、文字造型概念需清楚標示、既有正典及 L1–L3 重用、八個邏輯 Instruction Modules、具體重試／影片驗收行為，以本 draft 待 Owner 批准。  
**assumption**：首期採 provider-neutral、CapCut/Codex 作經實證的優先候選交接；不假定可直接從 ChatGPT 呼叫 CapCut，亦不鎖定模型/成本、參考功能或 1080p；只在 actual runtime 能力已驗證且獲授權時才選 L3。  
**unresolved**：需驗證照片參考、跨片角色/聲線、精準語義控制和實際輸出/成本能力；尚未制定完整 E4 specification、正式 acceptance mapping、實作版本/Skill architecture。  
**下一決策**：核准／修訂 E3 Workflow Blueprint＋Instruction Module Contracts 與 UIP，保留既有 Plugin 保護；再進 E4 Delta Plugin Design Specification。核准 E3 不授權實作、花任何點數、發布或更新插件。完整 E4 明確核准後才可交 E5 Delta Handoff 給 Plugin Builder。
