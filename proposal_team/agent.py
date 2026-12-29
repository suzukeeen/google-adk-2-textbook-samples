from google.adk import Agent
from pydantic import BaseModel, Field

MODEL = "gemini-3.8-flash"

CASES = {
    "小売": "雑貨店8店舗。在庫確認の問い合わせを自動化し、電話対応を月120時間から70時間に削減",
    "製造": "部品工場。点検記録の検索を自動化し、1件15分の作業を5分に短縮",
}
PRICES = {"初期設定": 300_000, "1か月の利用料": 80_000, "研修1回": 50_000}


def search_cases(industry: str) -> dict:
    """自社の導入事例を、業種で探す。

    Args:
        industry: 業種。「小売」または「製造」
    """
    if industry not in CASES:
        return {"status": "error", "message": f"{industry}の事例はありません"}
    return {"status": "success", "case": CASES[industry]}


def calculate_price(months: int, trainings: int) -> dict:
    """利用月数と研修の回数から、見積もりの合計を計算する。

    Args:
        months: 利用する月数。1以上
        trainings: 研修の回数。0以上
    """
    if months < 1 or trainings < 0:
        return {"status": "error", "message": "月数は1以上、研修は0以上で指定してください"}
    total = (
        PRICES["初期設定"]
        + PRICES["1か月の利用料"] * months
        + PRICES["研修1回"] * trainings
    )
    return {"status": "success", "unit_prices": PRICES, "total": total}


class Requirements(BaseModel):
    industry: str = Field(description="業種")
    problem: str = Field(description="解決したい困りごと")
    months: int = Field(description="利用する月数")
    trainings: int = Field(description="研修の回数")


interviewer = Agent(
    name="interviewer",
    model=MODEL,
    mode="task",
    description="提案に必要な業種、困りごと、利用月数、研修の回数を、利用者に聞いてそろえる",
    instruction="""
提案に必要な、業種、困りごと、利用月数、研修の回数をそろえてください。
足りない項目だけを、1回にまとめて質問してください。推測で埋めてはいけません。
""",
    output_schema=Requirements,
)

case_researcher = Agent(
    name="case_researcher",
    model=MODEL,
    mode="single_turn",
    description="業種を渡すと、近い導入事例を探して報告する",
    instruction="search_casesで事例を探し、結果だけを報告してください。なければ「事例なし」と報告してください。",
    tools=[search_cases],
)

estimator = Agent(
    name="estimator",
    model=MODEL,
    mode="single_turn",
    description="利用月数と研修の回数を渡すと、見積もりを計算して報告する",
    instruction="calculate_priceで計算し、内訳と合計を報告してください。自分で計算してはいけません。",
    tools=[calculate_price],
)

root_agent = Agent(
    name="proposal_leader",
    model=MODEL,
    description="専門の担当者と協力して、提案書を作るリーダー",
    instruction="""
提案書を作るチームのリーダーです。次の順に進めてください。
1. interviewerに、必要な条件をそろえてもらう
2. case_researcherとestimatorに、同時に依頼する
3. 結果をまとめ、「課題」「提案」「導入事例」「費用」の4つの見出しで提案書を書く
担当者の報告にない事例や金額を書いてはいけません。事例がなければ、その旨を書いてください。
""",
    sub_agents=[interviewer, case_researcher, estimator],
)
