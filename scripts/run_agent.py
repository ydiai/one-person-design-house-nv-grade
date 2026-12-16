import argparse
import datetime
import os
import pathlib
import requests


def load_text(path: str) -> str:
    p = pathlib.Path(path)
    return p.read_text(encoding="utf-8") if p.exists() else ""


def get_llm_config() -> tuple[str, str, str, dict, bool]:
    openrouter_key = (os.getenv("OPENROUTER_API_KEY") or "").strip()
    llm_key = (os.getenv("LLM_API_KEY") or "").strip()
    configured_base_url = (os.getenv("LLM_BASE_URL") or "").strip()

    if configured_base_url:
        use_openrouter = "openrouter.ai" in configured_base_url.lower()
        base_url = configured_base_url.rstrip("/")
    elif openrouter_key:
        use_openrouter = True
        base_url = "https://openrouter.ai/api/v1"
    else:
        use_openrouter = False
        base_url = "https://api.openai.com/v1"

    api_key = openrouter_key or llm_key

    if use_openrouter:
        model = (
            os.getenv("OPENROUTER_MODEL")
            or os.getenv("LLM_MODEL")
            or "openai/gpt-4o-mini"
        ).strip()
    else:
        model = (os.getenv("LLM_MODEL") or "gpt-4o-mini").strip()

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    if use_openrouter:
        referer = (
            os.getenv("OPENROUTER_REFERER")
            or os.getenv("GITHUB_SERVER_URL")
            or "https://github.com"
        ).strip()
        repo = (os.getenv("GITHUB_REPOSITORY") or "one-person-design-house").strip()
        title = (os.getenv("OPENROUTER_TITLE") or f"One-Person Design House ({repo})").strip()
        headers["HTTP-Referer"] = referer
        headers["X-Title"] = title

    return api_key, base_url, model, headers, use_openrouter


def call_llm(system_prompt: str, user_prompt: str) -> str:
    api_key, base_url, model, headers, use_openrouter = get_llm_config()

    if not api_key:
        return (
            "⚠️ 尚未設定 `OPENROUTER_API_KEY` 或 `LLM_API_KEY` Secret，目前以離線規則模式輸出摘要。\n\n"
            "請到 GitHub Repo `Settings -> Secrets and variables -> Actions` 新增 `OPENROUTER_API_KEY`（或 `LLM_API_KEY`）以啟用完整 AI Agent 分析。\n\n"
            f"### 系統收到的上下文摘要\n{user_prompt[:1200]}"
        )

    print(f"Calling LLM endpoint: {base_url}/chat/completions (model={model}, openrouter={use_openrouter})")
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
        print(f"LLM API error ({resp.status_code}): {resp.text[:1000]}")
    resp.raise_for_status()
    data = resp.json()
    choices = data.get("choices") or []
    if not choices or "message" not in choices[0]:
        raise RuntimeError(f"Unexpected LLM response payload: {str(data)[:1000]}")
    return choices[0]["message"]["content"]


def fetch_github_issues(repo: str, token: str):
    if not repo or not token:
        return []
    url = f"https://api.github.com/repos/{repo}/issues?state=open&per_page=30"
    resp = requests.get(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
        },
        timeout=30,
    )
    if resp.status_code != 200:
        print(f"Warning: failed to fetch open issues ({resp.status_code}): {resp.text[:500]}")
        return []
    return [i for i in resp.json() if "pull_request" not in i]


def fetch_single_issue(repo: str, token: str, number: int):
    url = f"https://api.github.com/repos/{repo}/issues/{number}"
    resp = requests.get(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
        },
        timeout=30,
    )
    if not resp.ok:
        print(f"GitHub fetch issue #{number} error ({resp.status_code}): {resp.text[:500]}")
    resp.raise_for_status()
    return resp.json()


def post_issue_comment(repo: str, token: str, number: int, body: str):
    url = f"https://api.github.com/repos/{repo}/issues/{number}/comments"
    resp = requests.post(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
        },
        json={"body": body},
        timeout=30,
    )
    if not resp.ok:
        print(f"GitHub post comment on #{number} error ({resp.status_code}): {resp.text[:500]}")
    resp.raise_for_status()


def select_agent_for_issue(title: str, body: str, labels: list[str]) -> tuple[str, str]:
    text = f"{title} {body} {' '.join(labels)}".lower()
    if any(k in text for k in [
        "analog", "mixed-signal", "rf", "rfic", "pll", "vco", "lna", "mixer", "pa",
        "adc", "dac", "bandgap", "ldo", "jitter", "vswr", "iip3", "workstream:analog",
        "workstream:mixed-signal", "workstream:rf"
    ]):
        return "Analog / Mixed-Signal / RFIC Agent", "agents/analog_rf_ms_agent.md"
    if any(k in text for k in ["timing", "sta", "dft", "scan", "floorplan", "p&r", "ir drop", "workstream:be-dft"]):
        return "BE & DFT Agent", "agents/be_dft_agent.md"
    if any(k in text for k in ["dv", "coverage", "testbench", "uvm", "assertion", "workstream:dv"]):
        return "DV Agent", "agents/dv_agent.md"
    if any(k in text for k in ["bring-up", "silicon", "ate", "yield", "wafer", "workstream:post-si"]):
        return "Post-Silicon Agent", "agents/post_si_agent.md"
    return "FE / RTL Agent", "agents/fe_rtl_agent.md"


def run_daily_sync():
    repo = os.getenv("GITHUB_REPOSITORY", "")
    token = os.getenv("GITHUB_TOKEN", "")
    pm_prompt = load_text("agents/pm_agent.md")
    schedule = load_text("program/master_schedule.yaml")
    risks = load_text("program/risk_register.yaml")
    dv_status = load_text("program/dv/dv_status.yaml")
    be_status = load_text("program/be_dft/be_status.yaml")
    issues = fetch_github_issues(repo, token)

    issue_lines = "\n".join(
        [f"- #{i['number']} [{', '.join(l['name'] for l in i.get('labels', []))}] {i['title']}" for i in issues]
    ) or "- 目前無開啟中的 GitHub Issues"

    user_prompt = (
        "請產出今日的一人 Design House SoC Program 每日同步報告（Markdown 格式）：\n\n"
        f"## Master Schedule\n{schedule}\n\n"
        f"## Risk Register\n{risks}\n\n"
        f"## DV Status\n{dv_status}\n\n"
        f"## BE / DFT Status\n{be_status}\n\n"
        f"## Open GitHub Issues\n{issue_lines}\n"
    )
    report = call_llm(pm_prompt, user_prompt)
    today = datetime.date.today().isoformat()
    out_dir = pathlib.Path("program/gate_reports")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"daily_sync_{today}.md"
    out_file.write_text(f"# Daily PM Sync Report ({today})\n\n{report}\n", encoding="utf-8")
    print(f"Generated {out_file}")


def run_route_issue(issue_number: int):
    repo = os.getenv("GITHUB_REPOSITORY", "")
    token = os.getenv("GITHUB_TOKEN", "")
    issue = fetch_single_issue(repo, token, issue_number)
    title = issue.get("title", "")
    body = issue.get("body") or ""
    labels = [l["name"] for l in issue.get("labels", [])]

    agent_name, agent_path = select_agent_for_issue(title, body, labels)
    agent_prompt = load_text(agent_path)
    schedule = load_text("program/master_schedule.yaml")

    user_prompt = (
        "有一張新的高難度跨工作流 Issue 需要你協助深度拆解與提出破局方案：\n"
        f"- **Issue #{issue_number}**: {title}\n"
        f"- **Labels**: {', '.join(labels) if labels else 'None'}\n"
        f"- **內容**:\n{body}\n\n"
        "請根據以下專案里程碑評估影響，並給出：(1) 物理/微架構根因與深度分析、(2) 交接給其他工作流的具體檢查項、(3) 可執行的驗證與 Sign-off 行動方案。\n"
        f"{schedule}\n"
    )
    reply = call_llm(agent_prompt, user_prompt)
    comment_body = f"### 🤖 {agent_name} 深度分析與破局建議\n\n{reply}"
    post_issue_comment(repo, token, issue_number, comment_body)
    print(f"Commented on issue #{issue_number} via {agent_name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", required=True, choices=["daily_sync", "route_issue"])
    parser.add_argument("--issue-number", type=int, required=False, default=0)
    args = parser.parse_args()

    if args.mode == "daily_sync":
        run_daily_sync()
    elif args.mode == "route_issue":
        if args.issue_number <= 0:
            raise ValueError("請提供有效的正整數 --issue-number")
        run_route_issue(args.issue_number)
