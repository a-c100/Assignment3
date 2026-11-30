import json
from pathlib import Path
from bs4 import BeautifulSoup

target = input("Enter URL: ").strip()

for path in Path("Data Sources/DEV").rglob("*.json"):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if data["url"] == target:
        soup = BeautifulSoup(data["content"], "html.parser")

        print("\nTITLE:")
        print(soup.title.get_text() if soup.title else "No title")
        print()

        print("\nHEADINGS:")
        for tag in soup.find_all(["h1", "h2", "h3"]):
            print(tag.name, "Token count:", len(tag.get_text().split()), "Preview:", tag.get_text(strip=True)[:80]
            )

        print("\nCONTENT:")
        print(soup.get_text(separator=" ", strip=True))
        print()

        break
else:
    print("URL not found in corpus.")