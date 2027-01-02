# Daily PM Sync Report (2027-01-02)

# 一人 Design House SoC Program 每日同步報告

## Master Schedule
**Program Name:** Mini-SoC-RF-01  
**Owner:** Founder (One-Person Design House)  
**Current Gate:** gate_1_spec_freeze  

### Milestones
| ID  | Name                                   | Target Date   | Status       | Dependencies                                                       |
|-----|----------------------------------------|---------------|--------------|--------------------------------------------------------------------|
| M1  | Gate 1 - Spec Freeze                  | 2026-12-28    | In Progress   | Architecture & Register Map signed off, PLL, SAR ADC & RF Transceiver link budget frozen |
| M2  | Gate 2 - RTL & AMS Behavioral Freeze   | 2027-01-18    | Planned      | Core RTL lint/CDC/UPF clean, DV functional coverage >= 90%, zero P0/P1 bugs, AMS co-simulation & RNM models verified |
| M3  | Gate 3 - Netlist & Analog Layout Freeze | 2027-02-08    | Planned      | Synthesis + DFT netlist stable, EM extraction & Post-layout simulation passed |
| M4  | Gate 4 - Tape-out                     | 2027-02-28    | Planned      | P&R & Sign-off (STA/IR/EM/DRC/LVS) clean, RF/Analog LVS/DRC & EM sign-off clean |

## Risk Register
### Risks
| ID    | Workstream               | Title                                                                 | Severity | Blocks                               | Mitigation                                                                 | Status |
|-------|-------------------------|-----------------------------------------------------------------------|----------|--------------------------------------|---------------------------------------------------------------------------|--------|
| R-001 | Analog / Mixed-Signal   | PLL 鎖定時間與輸出 Jitter 規格尚未最終定案                          | High     | Front-end Top Integration & Clock Constraint | 先以保守 Jitter 預算建立 SDC 時序約束，並於 Spec Freeze 前確認         | Open   |
| R-002 | RFIC                    | PA 滿載發射時透過封裝與基板對 VCO 的 Injection Pulling 風險         | High     | RF Floorplan & Top Integration       | 採用 2x LO 頻率規劃並於 VCO 周圍配置 Deep N-Well 與 Guard Ring       | Open   |

## DV Status
- **Code Coverage:** 72.5%
- **Functional Coverage:** 68.0%
- **Open P0 Bugs:** 0
- **Open P1 Bugs:** 1
- **Notes:** AXI burst boundary case 尚待 RTL 確認

## BE / DFT Status
- **Synthesis Clean:** true
- **DFT Scan Inserted:** false
- **Worst Negative Slack (ns):** -0.12
- **Total Negative Slack (ns):** -1.45
- **DRC LVS Status:** Not Started

## Open GitHub Issues
- #21 [workstream:analog, difficulty:nvidia-grade, blocker] [Analog->Op-Amp] Op-Amp 在高頻共模干擾下的非線性失真與相位延遲問題
- #20 [difficulty:nvidia-grade, blocker, workstream:architecture, workstream:fe] [Digital->Architecture] 亞穩態環境下非同步 FIFO 的時序違規與數據損壞風險
- #19 [difficulty:nvidia-grade, blocker, workstream:ADC, workstream:mixed-signal] [Mixed-Signal->ADC] 高速 SAR ADC 在不同 VDD 及溫度條件下的 Charge Injection 與 Aperture Jitter 相互影響導致的 ENOB 嚴重下降問題
- #18 [workstream:analog, difficulty:nvidia-grade, blocker] [Analog->LDO] LDO 在低壓啟動過程中受到高頻電源干擾影響的啟動失敗與過衝崩潰問題
- #17 [] [Mixed-Signal->ADC] 高速 SAR ADC 在高溫環境下的輸入信號統計特性突變引發的背景校正收斂失敗問題
- #16 [difficulty:nvidia-grade, blocker, workstream:architecture, workstream:fe] [Digital->Architecture] 跨時脈域寄存器依賴性導致的數據違規與時序崩潰風險
- #15 [workstream:analog, difficulty:nvidia-grade, blocker] [Analog->LDO] LDO 在高頻開關電源干擾下的瞬態響應崩潰與偏壓漂移問題
- #14 [] [Mixed-Signal->ADC] SAR ADC 在高頻共模噪聲干擾下的失真與 ENOB 崩潰問題
- #13 [] [Mixed-Signal->ADC] SAR ADC 在極端供電波動與高頻雜訊環境下的非線性失真與 ENOB 嚴重衰減問題
- #12 [difficulty:nvidia-grade, blocker, workstream:architecture, workstream:fe] [Digital->Architecture] 多主控 AXI4 環境下的動態時序崩潰與功能失效風險
- #11 [workstream:analog, difficulty:nvidia-grade, blocker] [Analog->Bandgap] Bandgap Reference 在高頻電磁干擾環境下的啟動失效與失調漂移問題
- #10 [difficulty:nvidia-grade, blocker, workstream:architecture, workstream:fe] [Digital->Architecture] 跨電源域隔離與時序違規引發的數據損壞與功能失效問題
- #9 [difficulty:nvidia-grade, blocker, workstream:architecture, workstream:fe] [Digital->Architecture] 跨邊界多主控 AXI4 環境下的時序競爭與死鎖風險
- #8 [difficulty:nvidia-grade, blocker, workstream:RFIC, workstream:rf] [RF->Transceiver] 高頻 LNA 在跨頻段操作下的增益不穩定與雜訊指標崩潰問題
- #7 [difficulty:nvidia-grade, blocker, workstream:rf] [RF->Transceiver] 強干擾環境下 RFIC 之增益壓縮與相位失真引起的相位噪聲爆炸性增長問題
- #6 [] [Mixed-Signal->ADC] SAR ADC 在高頻信號下的 Charge Injection 與 Jitter 交互影響導致的 ENOB 嚴重下降問題
- #5 [difficulty:nvidia-grade, blocker, workstream:RFIC, workstream:rf] [RF->Transceiver] TDD Transceiver 在高溫與高功率輸入下的增益壓縮與相位不穩定性問題
- #4 [difficulty:nvidia-grade, blocker, workstream:RFIC, workstream:rf] [RF->Transceiver] PA 驅動下的 I/Q 不平衡與相位抖動引起的頻率擾動問題
- #3 [difficulty:nvidia-grade, blocker, workstream:RFIC, workstream:rf] [RF->Transceiver] 高頻 LNA 與 TIA 在強干擾環境下的增益壓縮與相位失真問題
- #2 [difficulty:nvidia-grade, blocker, workstream:architecture, workstream:fe] [Digital->Architecture] 多主控 AXI4 環境下的動態時序崩潰與數據損壞
- #1 [workstream:analog, difficulty:nvidia-grade, blocker] [Analog->Signoff] Bandgap Start-up Bistability & LDO Load-Transient Ringing under Cold/SS Corner

---  
*報告生成日期：2023年10月5日*
