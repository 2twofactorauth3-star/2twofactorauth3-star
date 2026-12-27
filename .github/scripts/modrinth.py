import json
import re
import time
from http.client import HTTPException
from pathlib import Path
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[2]
URL = "https://api.modrinth.com/v2/user/RKmjiaZf/projects"
AGENT = "He3HaukaX-Profile/1.0 (https://github.com/2twofactorauth3-star)"
COUNTER = re.compile(
    r"(?m)^(\*\*\[[^\]\n]+\]\(https://modrinth\.com/user/He3HaukaX\) · )"
    r"[\d,.+K \u202f]+(\*\*)$"
)


def total_downloads(projects):
    if not isinstance(projects, list) or not projects:
        raise ValueError("Missing project list")
    counts = {}
    for project in projects:
        if not isinstance(project, dict):
            raise ValueError("Invalid project")
        key = project.get("id")
        count = project.get("downloads")
        if not isinstance(key, str) or not key or key in counts:
            raise ValueError("Missing or duplicate project ID")
        if type(count) is not int or count < 0:
            raise ValueError("Invalid download count")
        counts[key] = count
    return sum(counts.values())


def fetch_downloads():
    request = Request(URL, headers={"User-Agent": AGENT})
    for attempt in range(3):
        try:
            with urlopen(request, timeout=15) as response:
                return total_downloads(json.load(response))
        except (OSError, HTTPException, ValueError) as error:
            print(f"Modrinth request failed ({type(error).__name__})")
            if attempt < 2:
                time.sleep(3 * (attempt + 1))
    return None


def update_readme(path, value):
    original = path.read_text(encoding="utf-8")
    updated, matches = COUNTER.subn(r"\g<1>" + value + r"\g<2>", original)
    if matches != 1:
        raise ValueError(f"Expected one counter in {path.name}")
    if updated != original:
        path.write_text(updated, encoding="utf-8")


def main():
    total = fetch_downloads()
    value = f"{total:,}" if total is not None else "4.5K+"
    print(f"Modrinth downloads: {value}")
    update_readme(ROOT / "README.md", value)
    update_readme(ROOT / "README_RU.md", value.replace(",", "\u202f"))


if __name__ == "__main__":
    main()
