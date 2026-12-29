from typing import Literal

from google.adk import Agent, Event, Workflow
from google.adk.workflow import DEFAULT_ROUTE
from pydantic import BaseModel, Field


class Classification(BaseModel):
    reason: str = Field(description="そう判断した理由。1文で書く")
    label: Literal["BUG", "BILLING", "GENERAL", "HUMAN"]


classifier = Agent(
    name="classifier",
    model="gemini-3.8-flash",
    instruction="""
問い合わせを、次のどれか1つに分類してください。
- BUG: 製品が正しく動かない
- BILLING: 請求、支払い、返金
- GENERAL: 使い方や営業時間など、一般的な質問
- HUMAN: 上のどれにも決められない
""",
    output_schema=Classification,
)


def router(node_input: Classification):
    return Event(route=node_input.label)


def handle_bug():
    return Event(message="不具合の担当に引き継ぎます。")


def handle_billing():
    return Event(message="請求の担当に引き継ぎます。")


def handle_general():
    return Event(message="総合窓口に引き継ぎます。")


def handle_human():
    return Event(message="責任者が内容を確認します。")


root_agent = Workflow(
    name="ticket_router",
    edges=[
        ("START", classifier, router),
        (
            router,
            {
                "BUG": handle_bug,
                "BILLING": handle_billing,
                "GENERAL": handle_general,
                DEFAULT_ROUTE: handle_human,
            },
        ),
    ],
)
