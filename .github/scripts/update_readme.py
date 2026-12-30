"""Refresh cache-busting timestamps on GitHub stats card URLs in README.md."""

from datetime import datetime, timezone
from pathlib import Path
import re

README_PATH = Path("README.md")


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
    content = README_PATH.read_text(encoding="utf-8")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d%H")
    updated = update_cache_bust(content, stamp)
    README_PATH.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
