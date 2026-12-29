"""検索だけを評価する。正解の文が、上位3件に入った割合を出す。"""

import csv

from dotenv import load_dotenv

from manual_search.search import search

load_dotenv("manual_search/.env")

with open("manual_search/questions.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

hits = {"同じ言葉": [], "違う言葉": []}
for row in rows:
    found = search(row["question"])
    hit = any(row["answer"] in result["text"] for result in found)
    hits[row["kind"]].append(hit)
    if not hit:
        print("見つからない：", row["question"])

for kind, results in hits.items():
    print(f"{kind}：{sum(results)}/{len(results)}")
