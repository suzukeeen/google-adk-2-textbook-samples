"""問い合わせの評価ケースを、言い換えで増やす。

python synth_cases.py generate  候補を作り、candidates.csvに書き出す
python synth_cases.py build     人がokと書いた候補だけを、評価セットにする
"""

import csv
import json
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel

FOLDER = Path(__file__).parent / "ticket_router"
SOURCE = FOLDER / "tickets.evalset.json"
CANDIDATES = FOLDER / "candidates.csv"
OUTPUT = FOLDER / "synthetic.evalset.json"

PROMPT = """
次の問い合わせを、意味を変えずに3通りに言い換えてください。
1つ目は短くくだけた文、2つ目は長く遠回しな文、3つ目は誤字を含む文にします。
新しい用件や、実在する人名、会社名を加えないでください。

問い合わせ：{text}
"""


class Paraphrases(BaseModel):
    texts: list[str]


def generate():
    load_dotenv(FOLDER / ".env")
    client = genai.Client()
    cases = json.loads(SOURCE.read_text(encoding="utf-8"))["eval_cases"]
    with CANDIDATES.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["元のケース", "元の文", "言い換え", "正解", "確認"])
        for case in cases:
            turn = case["conversation"][0]
            text = turn["user_content"]["parts"][0]["text"]
            answer = turn["final_response"]["parts"][0]["text"]
            response = client.models.generate_content(
                model="gemini-3.8-flash",
                contents=PROMPT.format(text=text),
                config={
                    "response_mime_type": "application/json",
                    "response_schema": Paraphrases,
                },
            )
            for paraphrase in response.parsed.texts:
                writer.writerow([case["eval_id"], text, paraphrase, answer, ""])
    print(f"{CANDIDATES}を開き、使える行の「確認」にokと書いてください")


def build():
    with CANDIDATES.open(encoding="utf-8-sig", newline="") as f:
        rows = [row for row in csv.DictReader(f) if row["確認"].strip() == "ok"]
    cases = [
        {
            "eval_id": f"synthetic_{number:02}_{row['元のケース']}",
            "conversation": [
                {
                    "user_content": {"parts": [{"text": row["言い換え"]}]},
                    "final_response": {"parts": [{"text": row["正解"]}]},
                }
            ],
        }
        for number, row in enumerate(rows, start=1)
    ]
    data = {"eval_set_id": "synthetic", "eval_cases": cases}
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(cases)}件を書き出しました")


if __name__ == "__main__":
    {"generate": generate, "build": build}[sys.argv[1]]()
