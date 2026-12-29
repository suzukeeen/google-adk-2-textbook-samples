from typing import Literal

from google.adk import Agent, Context, Event, Workflow
from google.adk.apps import App
from google.adk.workflow import DEFAULT_ROUTE
from pydantic import BaseModel, Field

from manual_search.agent import root_agent as manual_agent
from refund_support.agent import root_agent as refund_agent
from refund_support.plugins import PersonalInfoPlugin, ToolLimitPlugin
from usage_logger.plugin import UsagePlugin


class Classification(BaseModel):
    reason: str = Field(description="そう判断した理由。1文で書く")
    label: Literal["MANUAL", "ORDER", "HUMAN"]


classifier = Agent(
    name="classifier",
    model="gemini-3.8-flash",
    instruction="""
通販サイトへの問い合わせを、次のどれか1つに分類してください。
- MANUAL: 返品、配送、保証、支払い、会員の決まりについての質問
- ORDER: 注文番号が書かれた、注文の確認や返金の依頼
- HUMAN: 苦情、けがや事故、上のどちらにも決められないもの
""",
    output_schema=Classification,
)


def router(ctx: Context, node_input: Classification):
    """次の担当には、分類の結果ではなく、元の問い合わせを渡す。"""
    text = "".join(part.text or "" for part in ctx.user_content.parts)
    return Event(route=node_input.label, output=text)


def handle_human():
    return Event(message="担当者が確認して、ご連絡します。")


root_agent = Workflow(
    name="support_desk",
    edges=[
        ("START", classifier, router),
        (
            router,
            {
                "MANUAL": manual_agent,
                "ORDER": refund_agent,
                DEFAULT_ROUTE: handle_human,
            },
        ),
    ],
)

app = App(
    name="support_desk",
    root_agent=root_agent,
    plugins=[
        # 値を返すプラグインより先に置く。後ろに置くと、呼ばれないことがある
        # 世界共通の窓口の単価。東京などを指定する場合は10%高い（1.65、8.25）
        UsagePlugin(input_price=1.5, output_price=7.5),
        PersonalInfoPlugin(),
        ToolLimitPlugin(),
    ],
)
