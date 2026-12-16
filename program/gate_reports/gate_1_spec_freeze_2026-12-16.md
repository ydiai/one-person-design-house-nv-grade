# Gate Audit Report: gate_1_spec_freeze (2026-12-16)

## 自動化指標檢查
- [PASS] 規格文件存在性檢查
- [HOLD] 高風險未關閉項目數：2

## PM Agent 關卡判定與建議
### C03 擴充版 Gate Audit 審查報告

#### 專案名稱: SoC Program
#### 關卡: Gate 1 - Specification Freeze
#### 審查日期: [填寫日期]
#### 審查人: [填寫審查人姓名]

---

#### 審查標準

1. **架構規格與 Register Map 已建立**
   - 檔案: `program/spec/soc_spec_summary.md`
   - 結果: [PASS]

2. **Analog / PLL / RFIC 關鍵電氣與介面規格無未受控的高風險阻塞**
   - 結果: [HOLD]
   - 高風險未關閉項目數: 2

3. **Master Schedule 目標時程已定義**
   - 結果: [PASS]

---

#### 自動化指標檢查結果

- 規格文件存在性檢查: [PASS]
- 高風險未關閉項目數: [HOLD]

---

#### 風險登錄表

| ID    | 工作流          | 標題                                                         | 嚴重性 | 阻塞項目                             | 緩解措施                                                         | 狀態  |
|-------|-----------------|------------------------------------------------------------|--------|-------------------------------------|------------------------------------------------------------------|-------|
| R-001 | Analog / Mixed-Signal | PLL 鎖定時間與輸出 Jitter 規格尚未最終定案               | High   | Front-end Top Integration & Clock Constraint | 先以保守 Jitter 預算建立 SDC 時序約束，並於 Spec Freeze 前確認 | Open  |
| R-002 | RFIC            | PA 滿載發射時透過封裝與基板對 VCO 的 Injection Pulling 風險 | High   | RF Floorplan & Top Integration      | 採用 2x LO 頻率規劃並於 VCO 周圍配置 Deep N-Well 與 Guard Ring | Open  |

---

#### 最終判定

**判定結果: HOLD**

---

#### 解鎖條件

1. **R-001**: PLL 鎖定時間與輸出 Jitter 規格需在 Spec Freeze 前最終定案，並確認無阻塞影響。
2. **R-002**: PA 滿載發射時的 Injection Pulling 風險需透過採用 2x LO 頻率規劃及配置 Deep N-Well 與 Guard Ring 的措施來關閉，並確認無阻塞影響。

---

#### 建議行動

- 針對高風險項目，建議立即召開專案會議，針對風險進行深入討論與行動計畫制定，以確保在下一次 Gate Audit 前能夠關閉相關風險。

---

#### 附註

請相關工作流負責人密切關注風險狀態，並在風險關閉後更新風險登錄表，以便於後續的 Gate Audit 審查。
