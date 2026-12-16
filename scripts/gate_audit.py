import argparse
import datetime
import pathlib
import requests
import yaml
from run_agent import get_llm_config, load_text


GATE_CRITERIA = {
    "gate_1_spec_freeze": [
        "架構規格與 Register Map 已建立（program/spec/soc_spec_summary.md 存在且非空）",
        "Analog / PLL / RFIC 關鍵電氣與介面規格無未受控的高風險阻塞",
        "Master Schedule 目標時程已定義",
    ],
    "gate_2_rtl_freeze": [
        "DV Functional Coverage >= 90%",
        "Open P0 Bugs == 0 且 Open P1 Bugs == 0",
        "RTL 核心模組與 AMS Behavioral Model 介面已凍結",
    ],
    "gate_3_netlist_freeze": [
        "Synthesis 已完成且無嚴重錯誤",
        "DFT Scan Chain 已插入",
        "Worst Negative Slack (WNS) >= -0.05 ns",
    ],
    "gate_4_tapeout": [
        "DRC / LVS Sign-off 通過",
        "WNS >= 0.0 ns",
        "Post-silicon Bring-up 與 ATE 測試計畫已就緒",
    ],
}


def _safe_yaml(path: str) -> dict:
    data = yaml.safe_load(load_text(path))
    return data if isinstance(data, dict) else {}


def evaluate_automated_checks(gate: str) -> list[str]:
    spec_path = pathlib.Path("program/spec/soc_spec_summary.md")
    spec_ok = spec_path.exists() and bool(spec_path.read_text(encoding="utf-8").strip())
    dv = _safe_yaml("program/dv/dv_status.yaml")
    be = _safe_yaml("program/be_dft/be_status.yaml")
    post = _safe_yaml("program/post_si/post_si_plan.yaml")
    risks_data = _safe_yaml("program/risk_register.yaml")
    raw_risks = risks_data.get("risks")
    risks = raw_risks if isinstance(raw_risks, list) else []

    high_open_risks = [
        r for r in risks
        if isinstance(r, dict) and r.get("severity") == "High" and r.get("status") == "Open"
    ]

    results = []
    if gate == "gate_1_spec_freeze":
        results.append(f"- [{'PASS' if spec_ok else 'FAIL'}] 規格文件存在性檢查")
        results.append(f"- [{'HOLD' if high_open_risks else 'PASS'}] 高風險未關閉項目數：{len(high_open_risks)}")
    elif gate == "gate_2_rtl_freeze":
        cov = dv.get("functional_coverage", 0)
        p0 = dv.get("open_p0_bugs", 99)
        p1 = dv.get("open_p1_bugs", 99)
        results.append(f"- [{'PASS' if cov >= 90 else 'FAIL'}] Functional Coverage = {cov}% (門檻 >= 90%)")
        results.append(f"- [{'PASS' if p0 == 0 and p1 == 0 else 'FAIL'}] Open Bugs: P0={p0}, P1={p1}")
    elif gate == "gate_3_netlist_freeze":
        syn = be.get("synthesis_clean", False)
        dft = be.get("dft_scan_inserted", False)
        wns = be.get("worst_negative_slack_ns", -99.0)
        results.append(f"- [{'PASS' if syn else 'FAIL'}] Synthesis Clean = {syn}")
        results.append(f"- [{'PASS' if dft else 'FAIL'}] DFT Scan Inserted = {dft}")
        results.append(f"- [{'PASS' if wns >= -0.05 else 'FAIL'}] WNS = {wns} ns (門檻 >= -0.05 ns)")
    elif gate == "gate_4_tapeout":
        drc = be.get("drc_lvs_status", "Unknown")
        wns = be.get("worst_negative_slack_ns", -99.0)
        ate = post.get("ate_vector_plan_ready", False)
        results.append(f"- [{'PASS' if drc == 'Clean' else 'FAIL'}] DRC/LVS = {drc}")
        results.append(f"- [{'PASS' if wns >= 0 else 'FAIL'}] Sign-off WNS = {wns} ns")
        results.append(f"- [{'PASS' if ate else 'FAIL'}] ATE Test Plan Ready = {ate}")
    return results


def call_gate_llm(system_prompt: str, user_prompt: str) -> str:
    api_key, base_url, model, headers, use_openrouter = get_llm_config()
    if not api_key:
        return (
            "⚠️ 尚未設定 `OPENROUTER_API_KEY` 或 `LLM_API_KEY` Secret，目前僅輸出自動化指標檢查結果。\n\n"
            "請到 GitHub Repo `Settings -> Secrets and variables -> Actions` 新增 `OPENROUTER_API_KEY`（或 `LLM_API_KEY`）以啟用 PM Agent 關卡判定。\n\n"
            f"### 系統收到的審查輸入\n{user_prompt[:1200]}"
        )

    print(f"Calling Gate Audit LLM endpoint: {base_url}/chat/completions (model={model}, openrouter={use_openrouter})")
    resp = requests.post(
        f"{base_url}/chat/completions",
        headers=headers,
        json={
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.2,
        },
        timeout=90,
    )
    if not resp.ok:
        print(f"Gate LLM API error ({resp.status_code}): {resp.text[:1000]}")
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--gate", required=True, choices=list(GATE_CRITERIA.keys()))
    args = parser.parse_args()

    auto_checks = "\n".join(evaluate_automated_checks(args.gate))
    criteria_text = "\n".join([f"- {c}" for c in GATE_CRITERIA[args.gate]])
    pm_prompt = load_text("agents/pm_agent.md")

    user_prompt = (
        f"請針對 `{args.gate}` 產出正式的 C03 擴充版 Gate Audit 審查報告，並給出明確的最終判定（PASS / CONDITIONAL PASS / HOLD）與解鎖條件。\n\n"
        f"### 關卡標準\n{criteria_text}\n\n"
        f"### 自動化指標檢查結果\n{auto_checks}\n\n"
        f"### 風險登錄表\n{load_text('program/risk_register.yaml')}\n"
    )
    ai_review = call_gate_llm(pm_prompt, user_prompt)
    today = datetime.date.today().isoformat()
    out_dir = pathlib.Path("program/gate_reports")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"{args.gate}_{today}.md"
    content = (
        f"# Gate Audit Report: {args.gate} ({today})\n\n"
        f"## 自動化指標檢查\n{auto_checks}\n\n"
        f"## PM Agent 關卡判定與建議\n{ai_review}\n"
    )
    out_file.write_text(content, encoding="utf-8")
    print(f"Generated {out_file}")


if __name__ == "__main__":
    main()
