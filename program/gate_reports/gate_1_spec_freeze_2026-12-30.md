# Gate Audit Report: gate_1_spec_freeze (2026-12-30)

## 自動化指標檢查
- [PASS] 規格文件存在性檢查
- [HOLD] 高風險未關閉項目數：2

## PM Agent 關卡判定與建議
### C03 擴充版 Gate Audit 審查報告

#### 專案名稱: SoC Program
#### Gate: Gate 1 - Specification Freeze
#### 審查日期: [填寫日期]
#### 審查人: [填寫審查人姓名]

---

#### 1. 關卡標準檢查

- **架構規格與 Register Map 已建立**  
  - 檢查結果: [PASS]  
  - 說明: program/spec/soc_spec_summary.md 文件存在且非空，符合要求。

- **Analog / PLL / RFIC 關鍵電氣與介面規格無未受控的高風險阻塞**  
  - 檢查結果: [HOLD]  
  - 說明: 目前有 2 項高風險未關閉項目，阻礙進一步進行。

- **Master Schedule 目標時程已定義**  
  - 檢查結果: [PASS]  
  - 說明: Master Schedule 目標時程已明確定義，符合要求。

---

#### 2. 自動化指標檢查結果

- 規格文件存在性檢查: [PASS]
- 高風險未關閉項目數: [HOLD] (2項)

---

#### 3. 風險登錄表

| ID     | 工作流          | 標題                                                         | 嚴重性 | 阻塞項目                           | 緩解措施                                                         | 狀態  |
|--------|----------------|------------------------------------------------------------|--------|-----------------------------------|------------------------------------------------------------------|-------|
| R-001  | Analog / Mixed-Signal | PLL 鎖定時間與輸出 Jitter 規格尚未最終定案                  | High   | Front-end Top Integration & Clock Constraint | 先以保守 Jitter 預算建立 SDC 時序約束，並於 Spec Freeze 前確認 | Open  |
| R-002  | RFIC           | PA 滿載發射時透過封裝與基板對 VCO 的 Injection Pulling 風險 | High   | RF Floorplan & Top Integration     | 採用 2x LO 頻率規劃並於 VCO 周圍配置 Deep N-Well 與 Guard Ring | Open  |

---

#### 4. 最終判定

- **最終判定: HOLD**
  
#### 5. 解鎖條件

為了將 Gate 1 的狀態從 HOLD 轉為 PASS，必須滿足以下條件：

1. **R-001**: PLL 鎖定時間與輸出 Jitter 規格必須在 Spec Freeze 前最終定案，並確認相關時序約束已更新。
2. **R-002**: PA 滿載發射時的 VCO Injection Pulling 風險必須完成緩解措施的實施，並提供相關測試數據以證明風險已降低至可接受範圍。

---

#### 6. 建議行動

- 定期檢查風險狀態，並確保相關工作流團隊針對高風險項目進行積極的跟進與解決。
- 召開專案會議，針對高風險項目進行討論，確保所有相關人員了解目前狀態及後續行動計畫。

---

#### 簽名

[填寫審查人姓名]  
[填寫職位]  
[填寫日期]  

--- 

此報告將作為後續專案進展的參考依據，請各相關單位遵循並執行必要的行動以確保專案順利推進。
