# One-Person Design House — NVIDIA-Grade Multi-Agent SoC/RFIC Program

已升級 **Issue Generator Agent**，具備對 **Analog、Digital（RTL/DV/BE/DFT）、Mixed-Signal 與 RFIC** 領域自主產生「NVIDIA 矽谷一線大廠級別」深度難題（Stress-Test / Corner-Case / Tape-out Killer Issues）的能力，並完全整合進原有的 `one-person-design-house` GitHub Actions 架構。

## 新增功能亮點
1. **三種觸發產生模式（`source_mode`）**：
   - `autonomous_challenge`（預設）：不需要先改 YAML，Agent 會直接針對指定領域（`analog`、`digital`、`mixed-signal`、`rf` 或 `all`）自主設計極端 PVT/Monte Carlo/電磁耦合/微架構死鎖級別的工程難題。
   - `from_program_state`：結合 `program/` 現有狀態與高風險指標，衍生出更刁鑽的跨領域連鎖效應考題。
   - `from_prompt`：將你輸入的一句話技術疑問，擴寫為具備量測指標、角點條件（Corner Matrix）與 Sign-off 驗收標準的硬核 Issue。
2. **完整涵蓋四大領域標籤與路由**：
   - `workstream:analog`、`workstream:fe`、`workstream:dv`、`workstream:be-dft`、`workstream:mixed-signal`、`workstream:rf`、`workstream:post-si`。
   - `scripts/run_agent.py` 與 `agents/` 也已同步擴充 `analog_rf_ms_agent.md`，讓 Issue Router 收到 Analog / Mixed-Signal / RF 難題時，能派出具備類比與射頻深度知識的 Agent 進行拆解與交接。
