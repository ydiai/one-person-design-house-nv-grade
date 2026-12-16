import json
import os
import pathlib
import random
import requests


DOMAIN_LABEL_MAP = {
    "analog": "workstream:analog",
    "digital": "workstream:fe",
    "mixed-signal": "workstream:mixed-signal",
    "rf": "workstream:rf",
}

OFFLINE_CHALLENGE_BANK = {
    "analog": {
        "title": "[Analog->Signoff] Bandgap Start-up Bistability & LDO Load-Transient Ringing under Cold/SS Corner",
        "domain": "analog",
        "labels": ["workstream:analog", "difficulty:nvidia-grade", "blocker"],
        "body": (
            "### 1. 致命問題場景與物理/微架構根因\n"
            "在低溫 `-40°C`、`SS` 製程角與慢速電源爬升（`VDD` ramp `0V -> 0.9V` in `500us`）下，Bandgap 啟動電路（Start-up Circuit）可能因漏電流不足進入零電流簡併態（Zero-Current Degenerate State）；同時 LDO 在數位模組喚醒瞬間承受 `10uA -> 50mA`（`tr = 5ns`）負載階躍時，因輸出級極點移動導致 Phase Margin 降至 `< 28°`，引發嚴重電源振鈴。\n\n"
            "### 2. 刁鑽復現條件與 Corner Matrix\n"
            "- **PVT Corners**: `SS / -40°C / VDD_min (0.81V)`, `FF / 125°C / VDD_max (0.99V)`\n"
            "- **Monte Carlo**: Local Mismatch + Global Process `6-sigma` (1000 runs)\n"
            "- **Stimulus**: `VDD` 非單調爬升（含 `50mV` 階梯回落）+ `5ns` 步進負載瞬態\n\n"
            "### 3. 量化驗收指標（Pass/Fail Thresholds）\n"
            "- Bandgap 100% Monte Carlo 樣本在 `< 20us` 內穩定建立參考電壓（誤差 `< ±1.5%`）\n"
            "- LDO 最大瞬態壓降 `ΔV_droop < 45mV`，恢復時間 `< 150ns`，全負載範圍 Phase Margin `> 52°`\n\n"
            "### 4. 跨工作流連鎖影響\n"
            "- **Digital / STA**: 若 LDO 壓降超過 `45mV`，數位 Core 關鍵路徑將出現動態 Setup Violation。\n"
            "- **Mixed-Signal / RF**: 偏壓電流漂移將直接惡化 PLL VCO 相位雜訊與 ADC 參考準位。\n\n"
            "### 5. 破局除錯與驗證檢查項\n"
            "- [ ] 檢查 Start-up 電路關斷閾值與亞閾值漏電（Sub-threshold Leakage）裕度\n"
            "- [ ] 補跑含封裝寄生電感（`L_pkg = 1.2nH`）與去耦電容 ESR 的後模擬（Post-layout Transient）\n"
            "- [ ] 產出行為級模型參數邊界供數位端更新 SDC 電壓降額（IR-Drop Derating）"
        ),
    },
    "digital": {
        "title": "[Digital->FE/DV/BE] Multi-Master AXI4 4KB-Boundary + Out-of-Order Credit Deadlock & Dynamic IR-Drop Timing Collapse",
        "domain": "digital",
        "labels": ["workstream:fe", "workstream:dv", "workstream:be-dft", "difficulty:nvidia-grade", "blocker"],
        "body": (
            "### 1. 致命問題場景與物理/微架構根因\n"
            "當 DMA 與 DSP Accelerator 同時對同一 Slave 發起跨 `4KB` 邊界的 `INCR16` 突發傳輸，且下游出現間歇性 Back-pressure（`BREADY/RREADY` 隨機拉低）與 Out-of-Order ID 交錯回傳時，AXI Crossbar 內部重排序緩衝區（ROB）與 Write Data FIFO 產生循環依賴死鎖；此外，DSP 向量單元滿載切換與 Scan Shift 共享 Clock Gating 造成局部動態壓降（Dynamic IR-Drop `> 8%`），導致 `SS / -40°C` 下關鍵路徑 Setup 崩潰。\n\n"
            "### 2. 刁鑽復現條件與 Corner Matrix\n"
            "- **DV Stimulus**: 雙主控同週期發起 `ARADDR = 32'h0000_0FF0, ARLEN = 8'h0F, ARSIZE = 3'b011`，搭配隨機 `1~17 cycle` Back-pressure 注入與多 ID 亂序回應\n"
            "- **CDC / UPF**: Core `200MHz` 與 Peripheral `50MHz` 非同步頻率微偏（`±500ppm`）+ 電源域喚醒序列\n"
            "- **STA / Physical**: `SSGNP / -40°C / 0.81V` + `CCWorst` RC 萃取 + 動態 Vector-based IR Drop\n\n"
            "### 3. 量化驗收指標（Pass/Fail Thresholds）\n"
            "- 連續 `100,000` 筆高壓隨機 AXI 交易零 Deadlock / Livelock，SVA 協定斷言 `100%` 通過\n"
            "- 含 Dynamic IR-Drop Derating 後 `WNS >= 0.00ns`、`TNS = 0.00ns`\n\n"
            "### 4. 跨工作流連鎖影響\n"
            "- **FE / RTL**: 需重構 ROB Credit 釋放機制與 `4KB` 邊界拆分狀態機。\n"
            "- **BE / DFT**: 需拆分 Functional/Scan Clock Gating 並加密局部 Decap 與 Power Stripe。\n\n"
            "### 5. 破局除錯與驗證檢查項\n"
            "- [ ] 建立 Formal Property（JasperGold / SymbiYosys）證明 ROB 滿載時 Forward Progress 必定成立\n"
            "- [ ] 在 DV 加入非同步時脈漂移（Clock Drift）與 Reset 隨機釋放測試\n"
            "- [ ] 匯出最高切換率 VCD 給後段執行 Vector-based Dynamic IR-Drop 分析"
        ),
    },
    "mixed-signal": {
        "title": "[Mixed-Signal->AMS] 12-bit 200MS/s SAR ADC Aperture Jitter & Digital SSN Substrate Coupling into Fractional-N PLL",
        "domain": "mixed-signal",
        "labels": ["workstream:mixed-signal", "difficulty:nvidia-grade", "blocker"],
        "body": (
            "### 1. 致命問題場景與物理/微架構根因\n"
            "在接近 Nyquist 頻率（`fin = 97.3MHz`）滿擺幅輸入時，SAR ADC 取樣時脈路徑受數位 Core 同時切換雜訊（SSN）透過共用封裝 Ground Bounce 與 P-Sub 基板耦合影響，導致有效孔徑抖動（Aperture Jitter）惡化至 `> 350fs_rms`；同時 Fractional-N PLL 的 DSM（Delta-Sigma Modulator）量化雜訊因電荷幫浦（Charge Pump）Up/Down 電流失配發生非線性折疊，產生嚴重 Fractional Spur。\n\n"
            "### 2. 刁鑽復現條件與 Corner Matrix\n"
            "- **Analog/MS Stimulus**: `fin = 97.3MHz`（Coherent Sampling）+ 數位 Core 執行最壞切換率乘加運算（Toggle Rate `> 45%`）\n"
            "- **PLL Channel**: 接近整數邊界通道（Near-Integer Channel, `F_frac = 1/1024 * F_ref`）\n"
            "- **Substrate Model**: 含 P-Sub RC 網格與封裝 Bondwire 互感模型（`k = 0.25`）\n\n"
            "### 3. 量化驗收指標（Pass/Fail Thresholds）\n"
            "- `fin = 97.3MHz` 下 ADC `SNDR >= 66.5dB`（`ENOB >= 10.75 bits`）、`SFDR >= 78dBc`\n"
            "- PLL 帶內 Integrated Jitter `< 250fs_rms`，Worst Fractional Spur `< -65dBc`\n\n"
            "### 4. 跨工作流連鎖影響\n"
            "- **Floorplan / Package**: 需重新評估 Guard Ring 寬度、獨立電源腳位與 Deep N-Well 隔離距離。\n"
            "- **Digital Calibration**: 需確認背景電容失配校正演算法在有基板雜訊干擾下不會發散。\n\n"
            "### 5. 破局除錯與驗證檢查項\n"
            "- [ ] 執行帶基板耦合網表的 Mixed-Signal Co-simulation（Spectre XPS / AMS）\n"
            "- [ ] 評估將取樣時脈緩衝器改為獨立 LDO 供電並採用全差分時脈樹\n"
            "- [ ] 驗證 Charge Pump 動態電流匹配校準（Dynamic Element Matching / Calibration）"
        ),
    },
    "rf": {
        "title": "[RFIC->RF/PKG] Sub-6GHz RX Out-of-Band Blocker Desensitization & PA-to-VCO Magnetic Injection Pulling under VSWR 3:1",
        "domain": "rf",
        "labels": ["workstream:rf", "difficulty:nvidia-grade", "blocker"],
        "body": (
            "### 1. 致命問題場景與物理/微架構根因\n"
            "在 `5.8GHz` 頻段 TDD 模式下，接收機（LNA + Passive Mixer + TIA）遭遇 `0dBm` @ `100MHz` 頻偏強帶外干擾（Out-of-Band Blocker）時，Mixer LO 驅動波形的非理想佔空比與重疊導通造成嚴重的互調與雜訊折疊（Reciprocal Mixing），使 Noise Figure 惡化超過 `6dB`；同時在發射模式下，當 PA 輸出遭遇天線失配（`VSWR = 3:1` 全相位掃描）時，PA 負載電感磁場透過基板與封裝耦合回 VCO 諧振腔，引發 Injection Pulling 與 EVM 崩潰。\n\n"
            "### 2. 刁鑽復現條件與 Corner Matrix\n"
            "- **RX Blocker Test**: Wanted signal `-95dBm` + CW Blocker `0dBm` @ `±100MHz` offset，掃描 `TT / SS / FF` 與 `-40°C ~ 125°C`\n"
            "- **TX Load-Pull**: PA 輸出功率 `+20dBm`，負載反射係數 `|Γ| = 0.5`（`VSWR 3:1`），相位掃描 `0° ~ 360°`（步進 `15°`）\n"
            "- **EM Extraction**: 包含 PA 輸出電感、Balun、VCO 電感與封裝 QFN/WLCSP 凸塊的完整 3D EM S-Parameter 模型（EMX / HFSS）\n\n"
            "### 3. 量化驗收指標（Pass/Fail Thresholds）\n"
            "- `0dBm` 帶外干擾下 RX Blocker NF `< 8.5dB`，帶外 `IIP3 >= +8dBm`，`IIP2 >= +45dBm`\n"
            "- `VSWR 3:1` 全相位下 VCO 頻率牽引偏移 `< 50kHz`，TX 1024-QAM `EVM < -38dB`\n\n"
            "### 4. 跨工作流連鎖影響\n"
            "- **RF Layout / Package**: 需調整 PA 與 VCO 電感擺放夾角（正交配置）與屏蔽層設計。\n"
            "- **Digital Front-End (DFE)**: 需評估 DPD（數位預失真）與 IQ Imbalance 補償在 VSWR 變化下的收斂速度。\n\n"
            "### 5. 破局除錯與驗證檢查項\n"
            "- [ ] 匯出含 VCO、PA Balun 與封裝走線的多埠 S 參數模型進行 Harmonic Balance + Envelope 模擬\n"
            "- [ ] 檢查 25% Duty-Cycle LO Generator 在 `SS / 125°C` 下的上升/下降時間不對稱性\n"
            "- [ ] 建立 IIP2 數位輔助校準（Mixer Gate Bias DAC Calibration）掃描流程"
        ),
    },
}


def load_text(path: str) -> str:
    p = pathlib.Path(path)
    return p.read_text(encoding="utf-8") if p.exists() else ""


def build_program_context() -> str:
    sections = [
        ("Master Schedule", "program/master_schedule.yaml"),
        ("Risk Register", "program/risk_register.yaml"),
        ("Spec Summary", "program/spec/soc_spec_summary.md"),
        ("DV Status", "program/dv/dv_status.yaml"),
        ("BE / DFT Status", "program/be_dft/be_status.yaml"),
        ("Post-Si Plan", "program/post_si/post_si_plan.yaml"),
    ]
    parts = []
    for title, path in sections:
        content = load_text(path).strip()
        if content:
            parts.append(f"## {title}\n{content}")
    return "\n\n".join(parts)


def resolve_domain(target_domain: str) -> str:
    if target_domain in OFFLINE_CHALLENGE_BANK:
        return target_domain
    return random.choice(["analog", "digital", "mixed-signal", "rf"])


def get_llm_config() -> tuple[str, str, str, dict]:
    openrouter_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    llm_key = os.getenv("LLM_API_KEY", "").strip()
    configured_base_url = os.getenv("LLM_BASE_URL", "").strip()

    use_openrouter = bool(openrouter_key) or ("openrouter.ai" in configured_base_url.lower())
    api_key = openrouter_key or llm_key

    if use_openrouter:
        base_url = (configured_base_url or "https://openrouter.ai/api/v1").rstrip("/")
        model = os.getenv("OPENROUTER_MODEL") or os.getenv("LLM_MODEL") or "openai/gpt-4o-mini"
    else:
        base_url = (configured_base_url or "https://api.openai.com/v1").rstrip("/")
        model = os.getenv("LLM_MODEL") or "gpt-4o-mini"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    if use_openrouter:
        referer = os.getenv("OPENROUTER_REFERER") or os.getenv("GITHUB_SERVER_URL", "https://github.com")
        repo = os.getenv("GITHUB_REPOSITORY", "one-person-design-house")
        title = os.getenv("OPENROUTER_TITLE") or f"One-Person Design House ({repo})"
        headers["HTTP-Referer"] = referer
        headers["X-Title"] = title

    return api_key, base_url, model, headers


def call_llm_json(system_prompt: str, user_prompt: str, chosen_domain: str) -> dict:
    api_key, base_url, model, headers = get_llm_config()

    if not api_key:
        fallback = dict(OFFLINE_CHALLENGE_BANK[chosen_domain])
        fallback["body"] += (
            "\n\n> ℹ️ 目前未設定 `OPENROUTER_API_KEY` 或 `LLM_API_KEY`，已啟用內建 NVIDIA-Grade 領域考題庫產生此難題；"
            "設定後可透過 OpenRouter 或其他相容端點無限動態生成全新題目。"
        )
        return fallback

    resp = requests.post(
        f"{base_url}/chat/completions",
        headers=headers,
        json={
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.65,
        },
        timeout=60,
    )
    resp.raise_for_status()
    raw = resp.json()["choices"][0]["message"]["content"].strip()
    if raw.startswith("```"):
        lines = raw.splitlines()
        raw = "\n".join(line for line in lines if not line.strip().startswith("```")).strip()
    return json.loads(raw)


def fetch_open_titles(repo: str, token: str) -> list[str]:
    if not repo or not token:
        return []
    resp = requests.get(
        f"https://api.github.com/repos/{repo}/issues?state=open&per_page=100",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
        },
        timeout=30,
    )
    if resp.status_code != 200:
        return []
    return [i.get("title", "").strip() for i in resp.json() if "pull_request" not in i]


def create_issue(repo: str, token: str, title: str, body: str, labels: list[str], existing_titles: list[str]):
    if title.strip() in existing_titles:
        title = f"{title.strip()} [Stress-Case #{random.randint(100, 999)}]"

    if not repo or not token:
        print("Missing GITHUB_REPOSITORY or GITHUB_TOKEN; dry-run output:")
        print("TITLE:", title)
        print("LABELS:", labels)
        print("BODY:\n", body)
        return

    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
    }
    payload = {"title": title[:250], "body": body}
    if labels:
        payload["labels"] = labels

    created = requests.post(
        f"https://api.github.com/repos/{repo}/issues",
        headers=headers,
        json=payload,
        timeout=30,
    )
    if created.status_code == 422 and "labels" in payload:
        print(f"422 with labels {payload['labels']}: {created.text}; retrying without labels...")
        payload.pop("labels")
        created = requests.post(
            f"https://api.github.com/repos/{repo}/issues",
            headers=headers,
            json=payload,
            timeout=30,
        )

    if not created.ok:
        print("GitHub API error response:", created.status_code, created.text)
    created.raise_for_status()
    data = created.json()
    print(f"Created NVIDIA-grade issue #{data['number']}: {data['title']}")
    return data
    

def main():
    repo = os.getenv("GITHUB_REPOSITORY", "")
    token = os.getenv("GITHUB_TOKEN", "")
    source_mode = os.getenv("SOURCE_MODE", "autonomous_challenge").strip()
    target_domain_raw = os.getenv("TARGET_DOMAIN", "all").strip()
    difficulty = os.getenv("DIFFICULTY", "nvidia-tapeout-killer").strip()
    custom_prompt = os.getenv("CUSTOM_PROMPT", "").strip()

    chosen_domain = resolve_domain(target_domain_raw)
    sys_prompt = load_text("agents/issue_generator_agent.md")
    program_ctx = build_program_context()
    existing_titles = fetch_open_titles(repo, token)
    existing_summary = "\n".join(f"- {t}" for t in existing_titles[:20]) or "- 無"

    if source_mode == "from_prompt":
        if not custom_prompt:
            raise ValueError("source_mode 為 from_prompt 時，必須提供 CUSTOM_PROMPT")
        user_prompt = (
            f"請針對領域 `{chosen_domain}`（難度等級：`{difficulty}`），將以下工程問題擴寫為 NVIDIA 矽谷一線大廠級別的深度難題 Issue：\n\n"
            f"{custom_prompt}\n\n"
            f"### 專案背景參考\n{program_ctx}\n\n"
            f"### 避免重複的現有 Issue 標題\n{existing_summary}"
        )
    elif source_mode == "from_program_state":
        user_prompt = (
            f"請結合以下 SoC/RFIC 專案狀態，針對領域 `{chosen_domain}`（難度等級：`{difficulty}`），"
            "挖掘一個最容易在流片前被忽略、且會引發跨領域連鎖崩潰的極端難題：\n\n"
            f"{program_ctx}\n\n"
            f"### 避免重複的現有 Issue 標題\n{existing_summary}"
        )
    else:
        user_prompt = (
            f"請自主設計一道 `{chosen_domain}` 領域的全新硬核工程難題（難度等級：`{difficulty}`），"
            "水準必須等同 NVIDIA / Broadcom Principal Architect 在 Tape-out Review 提出的致命 Corner-Case 考驗。"
            "題目必須包含具體物理機制、PVT/Monte Carlo/EM/時脈數值條件與量化 Pass/Fail 門檻，且不可與下方既有 Issue 重複：\n\n"
            f"### 專案規格背景\n{program_ctx}\n\n"
            f"### 既有 Issue 標題（請設計全新不同面向的難題）\n{existing_summary}"
        )

    issue_obj = call_llm_json(sys_prompt, user_prompt, chosen_domain)
    title = issue_obj.get("title", f"[{chosen_domain.upper()}] NVIDIA-Grade Silicon Stress Challenge")
    body = issue_obj.get("body", user_prompt)
    labels = list(issue_obj.get("labels") or [])

    domain_label = DOMAIN_LABEL_MAP.get(chosen_domain)
    if domain_label and domain_label not in labels:
        labels.append(domain_label)
    if "difficulty:nvidia-grade" not in labels:
        labels.append("difficulty:nvidia-grade")

    create_issue(repo, token, title, body, labels, existing_titles)


if __name__ == "__main__":
    main()
