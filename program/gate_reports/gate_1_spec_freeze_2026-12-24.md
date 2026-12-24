# Gate Audit Report: gate_1_spec_freeze (2026-12-24)

## 自動化指標檢查
- [PASS] 規格文件存在性檢查
- [HOLD] 高風險未關閉項目數：2

## PM Agent 關卡判定與建議
### C03 擴充版 Gate Audit 審查報告

#### 專案名稱: SoC Program
#### 關卡: Gate 1 - Spec Freeze
#### 審查日期: [填寫日期]
#### 審查人: [填寫審查人姓名]

---

#### 1. 關卡標準檢查

- **架構規格與 Register Map 已建立**  
  - 檢查結果: [PASS]  
  - 說明: program/spec/soc_spec_summary.md 文件存在且內容完整。

- **Analog / PLL / RFIC 關鍵電氣與介面規格無未受控的高風險阻塞**  
  - 檢查結果: [HOLD]  
  - 說明: 目前有 2 項高風險未關閉項目，詳情見風險登錄表。

- **Master Schedule 目標時程已定義**  
  - 檢查結果: [PASS]  
  - 說明: Master Schedule 已明確定義，符合要求。

---

#### 2. 自動化指標檢查結果

- 規格文件存在性檢查: [PASS]
- 高風險未關閉項目數: [HOLD]

---

#### 3. 風險登錄表

| ID    | 工作流          | 標題                                                        | 嚴重性 | 阻塞項目                          | 緩解措施                                                                 | 狀態  |
|-------|-----------------|-------------------------------------------------------------|--------|-----------------------------------|--------------------------------------------------------------------------|-------|
| R-001 | Analog / Mixed-Signal | PLL 鎖定時間與輸出 Jitter 規格尚未最終定案               | High   | Front-end Top Integration & Clock Constraint | 先以保守 Jitter 預算建立 SDC 時序約束，並於 Spec Freeze 前確認               | Open  |
| R-002 | RFIC            | PA 滿載發射時透過封裝與基板對 VCO 的 Injection Pulling 風險 | High   | RF Floorplan & Top Integration     | 採用 2x LO 頻率規劃並於 VCO 周圍配置 Deep N-Well 與 Guard Ring         | Open  |

---

#### 4. 最終判定

- **最終判定: HOLD**
  
#### 5. 解鎖條件

為了將 Gate 1 - Spec Freeze 的狀態從 HOLD 轉為 PASS，需滿足以下條件：

1. **關閉高風險項目 R-001**: 確認 PLL 鎖定時間與輸出 Jitter 規格已最終定案，並更新相關文檔。
2. **關閉高風險項目 R-002**: 確認 PA 滿載發射時對 VCO 的 Injection Pulling 風險已被有效緩解，並更新相關文檔。

---

#### 6. 建議行動

- 定期檢視風險登錄表，確保高風險項目的進展與緩解措施的有效性。
- 安排專項會議以針對高風險項目進行深入討論，確保所有相關團隊對解決方案達成共識。

---

#### 7. 附註

請相關團隊儘快針對上述解鎖條件進行行動，以便於下一次審查時能夠順利通過 Gate 1 - Spec Freeze。

--- 

[填寫審查人姓名]  
[填寫審查人職位]  
[填寫公司名稱]  
[填寫聯絡資訊]  
