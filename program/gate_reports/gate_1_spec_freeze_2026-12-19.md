# Gate Audit Report: gate_1_spec_freeze (2026-12-19)

## 自動化指標檢查
- [PASS] 規格文件存在性檢查
- [HOLD] 高風險未關閉項目數：2

## PM Agent 關卡判定與建議
### C03 擴充版 Gate Audit 審查報告

#### 專案名稱: SoC Program
#### 關卡: Gate 1 - Spec Freeze
#### 審查日期: [填入日期]
#### 審查人員: [填入審查人員姓名]

---

#### 1. 關卡標準檢查

- **架構規格與 Register Map 已建立**: 
  - 檔案 `program/spec/soc_spec_summary.md` 存在且非空。
  - **結果**: [PASS]

- **Analog / PLL / RFIC 關鍵電氣與介面規格無未受控的高風險阻塞**: 
  - 目前有 2 項高風險項目尚未關閉。
  - **結果**: [HOLD]

- **Master Schedule 目標時程已定義**: 
  - 目標時程已明確定義並納入 Master Schedule。
  - **結果**: [PASS]

---

#### 2. 自動化指標檢查結果

- 規格文件存在性檢查: [PASS]
- 高風險未關閉項目數: [HOLD]

---

#### 3. 風險登錄表

| ID     | 工作流          | 標題                                                         | 嚴重性 | 阻塞項目                        | 緩解措施                                                       | 狀態  |
|--------|----------------|------------------------------------------------------------|--------|--------------------------------|----------------------------------------------------------------|-------|
| R-001  | Analog / Mixed-Signal | PLL 鎖定時間與輸出 Jitter 規格尚未最終定案                     | High   | Front-end Top Integration & Clock Constraint | 先以保守 Jitter 預算建立 SDC 時序約束，並於 Spec Freeze 前確認 | Open  |
| R-002  | RFIC           | PA 滿載發射時透過封裝與基板對 VCO 的 Injection Pulling 風險 | High   | RF Floorplan & Top Integration  | 採用 2x LO 頻率規劃並於 VCO 周圍配置 Deep N-Well 與 Guard Ring | Open  |

---

#### 4. 最終判定

- **判定結果**: HOLD
- **解鎖條件**:
  1. 所有高風險項目 (R-001, R-002) 必須關閉，並提供相應的證明文件。
  2. 需確認 PLL 鎖定時間與輸出 Jitter 規格已最終定案，並更新相關文檔。
  3. 需確認 PA 滿載發射時的 Injection Pulling 風險已被有效管理，並更新風險登錄表。

---

#### 5. 建議行動

- 建議相關工作流團隊加速處理高風險項目，並定期更新風險狀態以便於後續審查。
- 進行定期會議以檢討進度，確保所有解鎖條件能在預定時間內滿足。

---

#### 6. 附註

- 本報告將作為後續 Gate Audit 的參考依據，請各工作流團隊重視並積極回應。

---

[填入審查人員姓名]  
[填入日期]  
「一人 Design House」專案管理中心
