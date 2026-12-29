from pathlib import Path

from google.adk import Agent, Event, Workflow
from google.adk.workflow import JoinNode, RetryConfig
from pydantic import BaseModel, Field

MATERIALS = Path(__file__).parent / "materials"
MODEL = "gemini-3.8-flash"


class Finding(BaseModel):
    good_points: list[str] = Field(description="導入を後押しする事実")
    concerns: list[str] = Field(description="注意が必要な事実")


def create_researcher(name: str, viewpoint: str, filename: str) -> Agent:
    """1つの観点だけを調べる担当者を作る。"""
    material = (MATERIALS / filename).read_text(encoding="utf-8")
    return Agent(
        name=name,
        model=MODEL,
        instruction=f"""
業務ツールの導入検討で、「{viewpoint}」だけを調べる担当者です。
次の資料に書かれた事実だけを使い、数字は省略せずに書いてください。

{material}
""",
        output_schema=Finding,
        retry_config=RetryConfig(max_attempts=3),
        timeout=60,
    )


def keep_question(node_input: str):
    """質問を保存し、そのまま次の担当者にも渡す。"""
    return Event(output=node_input, state={"question": node_input})


cost = create_researcher("cost", "費用", "cost.md")
security = create_researcher("security", "安全性", "security.md")
usability = create_researcher("usability", "使いやすさ", "usability.md")

collect = JoinNode(name="collect")

writer = Agent(
    name="writer",
    model=MODEL,
    instruction="""
調査結果をもとに、次の質問に答えるレポートを書いてください。

質問：{question}

- 見出しは「結論」「費用」「安全性」「使いやすさ」「導入前に確認すること」の5つ
- 結論は2文以内。「導入してよい」「条件付きで導入してよい」「すすめない」のどれかを選び、
  質問の条件に触れて理由を書く。質問にない人数や期間を補わない
- 調査結果にない事実や数字を加えない
- 全体で600字以内
""",
)

root_agent = Workflow(
    name="tool_research",
    edges=[
        ("START", keep_question),
        (keep_question, cost, collect),
        (keep_question, security, collect),
        (keep_question, usability, collect),
        (collect, writer),
    ],
)
