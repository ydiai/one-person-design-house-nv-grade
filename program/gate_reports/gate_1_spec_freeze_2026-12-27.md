# Gate Audit Report: gate_1_spec_freeze (2026-12-27)

## 自動化指標檢查
- [PASS] 規格文件存在性檢查
- [HOLD] 高風險未關閉項目數：2

## PM Agent 關卡判定與建議
### C03 擴充版 Gate Audit 審查報告

#### 專案名稱: SoC Program
#### Gate: gate_1_spec_freeze
#### 審查日期: [填入日期]
#### 審查人: [填入審查人姓名]

---

#### 一、關卡標準檢查

1. **架構規格與 Register Map 已建立**
   - 檔案: `program/spec/soc_spec_summary.md`
   - 檢查結果: [PASS]

2. **Analog / PLL / RFIC 關鍵電氣與介面規格無未受控的高風險阻塞**
   - 檢查結果: [HOLD]
   - 高風險未關閉項目數: 2

3. **Master Schedule 目標時程已定義**
   - 檢查結果: [PASS]

---

#### 二、自動化指標檢查結果

- 規格文件存在性檢查: [PASS]
- 高風險未關閉項目數: [HOLD]

---

#### 三、風險登錄表

| ID    | 工作流          | 標題                                                         | 嚴重性 | 阻塞項目                          | 緩解措施                                                         | 狀態  |
|-------|-----------------|------------------------------------------------------------|--------|----------------------------------|------------------------------------------------------------------|-------|
| R-001 | Analog / Mixed-Signal | PLL 鎖定時間與輸出 Jitter 規格尚未最終定案                  | High   | Front-end Top Integration & Clock Constraint | 先以保守 Jitter 預算建立 SDC 時序約束，並於 Spec Freeze 前確認 | Open  |
| R-002 | RFIC            | PA 滿載發射時透過封裝與基板對 VCO 的 Injection Pulling 風險 | High   | RF Floorplan & Top Integration   | 採用 2x LO 頻率規劃並於 VCO 周圍配置 Deep N-Well 與 Guard Ring | Open  |

---

#### 四、最終判定

**最終判定: HOLD**

#### 解鎖條件
1. **R-001**: PLL 鎖定時間與輸出 Jitter 規格需在 Spec Freeze 前確認並最終定案。
2. **R-002**: PA 滿載發射時的 Injection Pulling 風險需完成緩解措施，並提供相關測試數據以證明風險已被有效控制。

---

#### 五、後續行動建議
- 建議定期檢視風險登錄表，確保所有高風險項目能在 Spec Freeze 前獲得解決。
- 進行風險評估會議，針對未關閉的高風險項目制定具體的行動計畫。

---

#### 六、附註
本報告僅為內部審查用途，請妥善保存並遵循後續行動建議以確保專案順利進行。
