"""Validate every JSONL record and verify sources without storing full articles."""

import json, re, time
from pathlib import Path
from datetime import datetime, timezone
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from bs4 import BeautifulSoup


def main():
    cases = [
        json.loads(l) for l in Path("eval/golden_set.jsonl").read_text().splitlines()
    ]
    assert len(cases) == 20
    session = requests.Session()
    session.headers["User-Agent"] = "BrandVoiceEval/1.0 (source verification)"
    session.mount(
        "https://",
        HTTPAdapter(
            max_retries=Retry(
                total=3, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504]
            )
        ),
    )
    report = []
    urls = set()
    for i, c in enumerate(cases, 1):
        d = json.loads(Path(f"eval/fly_raw/blog-{i:02}.json").read_text())
        assert d["id"] == c["id"]
        assert d["url"] == c["metadata"]["source_url"]
        assert d["url"] not in urls
        urls.add(d["url"])
        assert 0 < len(d["excerpt"].split()) <= 25 and 10 <= len(d["terminology"]) <= 20
        assert "[PASTE ACTUAL" not in c["expected_output"]
        for attempt in range(4):
            try:
                r = session.get(d["url"], timeout=45)
                r.raise_for_status()
                break
            except requests.RequestException:
                if attempt == 3:
                    raise
                time.sleep(2**attempt)
        assert r.status_code == 200
        soup = BeautifulSoup(r.content, "html.parser")
        article = soup.select_one("article") or soup.select_one("main")
        assert article is not None
        text = " ".join(article.get_text(" ", strip=True).split())
        assert d["excerpt"] in text, f"Excerpt mismatch: {c['id']}"
        assert all(
            re.search(r"(?<!\w)" + re.escape(t) + r"(?!\w)", text, re.I)
            for t in d["terminology"]
        ), f"Term mismatch: {c['id']}"
        report.append(
            {
                "id": c["id"],
                "url": r.url,
                "http_status": 200,
                "excerpt_words": len(d["excerpt"].split()),
                "verified_at": datetime.now(timezone.utc).isoformat(),
            }
        )
        print(c["id"], "HTTP 200; excerpt verified", flush=True)
        time.sleep(1)
    assert (
        len(set(Path("eval/fly_raw/terminology.txt").read_text().splitlines())) >= 122
    )
    Path("eval/source_verification.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
