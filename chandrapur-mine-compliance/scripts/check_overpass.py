import re
import requests

HEADERS = {"User-Agent": "chandrapur-mine-compliance/0.1 (hackathon prototype; contact: your_email@example.com)"}
URLS = ["https://overpass.kumi.systems/api/interpreter",
        "https://overpass.private.coffee/api/interpreter"]

QUERIES = {
    "count": '[out:json][timeout:25];way["waterway"="river"](19.9,79.2,20.0,79.3);out count;',
    "ids": '[out:json][timeout:25];way["waterway"="river"](19.9,79.2,20.0,79.3);out ids;',
}

for url in URLS:
    host = url.split("/")[2]
    for label, q in QUERIES.items():
        try:
            r = requests.post(url, data={"data": q}, headers=HEADERS, timeout=60)
            ctype = r.headers.get("Content-Type")
            body = r.text
            text_only = re.sub(r"<[^>]+>", " ", body)
            text_only = re.sub(r"\s+", " ", text_only).strip()
            print(f"{host} [{label}] HTTP {r.status_code} | {ctype}")
            print("   ", text_only[:600], "\n")
        except Exception as ex:
            print(f"{host} [{label}] ERROR {ex}\n")