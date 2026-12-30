"""Update README.md with latest public repositories and fresh stats cache-busting."""

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import urllib.request

README_PATH = Path("README.md")
START_MARKER = "<!-- LATEST_REPOS:START -->"
END_MARKER = "<!-- LATEST_REPOS:END -->"


def fetch_latest_repos(username: str, token: str | None, limit: int = 5) -> list[dict]:
    """Fetch the most recently pushed non-fork public repositories for username."""
    url = f"https://api.github.com/users/{username}/repos?sort=pushed&direction=desc&per_page=20&type=owner"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "github-readme-updater",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        repos = json.loads(resp.read().decode("utf-8"))

    filtered = [
        repo
        for repo in repos
        if not repo.get("fork")
        and not repo.get("archived")
        and repo.get("name", "").lower() != username.lower()
    ]
    return filtered[:limit]


def format_repos_table(repos: list[dict]) -> str:
    """Render repositories as a Markdown table."""
    lines = [
        "| Repository | Description | Language | Updated |",
        "| :--- | :--- | :---: | :---: |",
    ]
    for repo in repos:
        name = repo["name"]
        url = repo["html_url"]
        desc = (repo.get("description") or "—").replace("|", "\\|").strip()
        lang = repo.get("language") or "—"
        updated = (repo.get("pushed_at") or "")[:10] or "—"
        lines.append(f"| [{name}]({url}) | {desc} | `{lang}` | {updated} |")
    return "\n".join(lines)


def update_cache_bust(content: str, stamp: str) -> str:
    """Refresh cache_bust query parameters on stats card image URLs."""
    pattern = re.compile(
        r"(https://(?:github-profile-summary-cards\.vercel\.app|streak-stats\.demolab\.com)/[^\s\"']+)"
    )

    def _replace(match: re.Match[str]) -> str:
        url = match.group(1)
        if "cache_bust=" in url:
            return re.sub(r"cache_bust=[^&\s\"']+", f"cache_bust={stamp}", url)
        sep = "&" if "?" in url else "?"
        return f"{url}{sep}cache_bust={stamp}"

    return pattern.sub(_replace, content)


def main() -> None:
    username = os.environ.get("GITHUB_USERNAME", "DhigveerrajuG")
    token = os.environ.get("GITHUB_TOKEN")

    content = README_PATH.read_text(encoding="utf-8")
    repos = fetch_latest_repos(username, token)

    if START_MARKER in content and END_MARKER in content and repos:
        table = format_repos_table(repos)
        block = f"{START_MARKER}\n{table}\n{END_MARKER}"
        content = re.sub(
            rf"{re.escape(START_MARKER)}.*?{re.escape(END_MARKER)}",
            block,
            content,
            flags=re.DOTALL,
        )

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d%H")
    content = update_cache_bust(content, stamp)
    README_PATH.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
