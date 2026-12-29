from google.adk import Agent, Context, Event, Workflow
from google.adk.events import RequestInput
from pydantic import BaseModel, Field

AUTO_APPROVE_LIMIT = 10_000  # この金額未満は自動で承認する


class Expense(BaseModel):
    item: str = Field(description="購入するもの、または費用の内容")
    amount: int | None = Field(description="金額（円）。書かれていなければnull")
    purpose: str | None = Field(description="目的。書かれていなければnull")


extractor = Agent(
    name="extractor",
    model="gemini-3.8-flash",
    instruction="""
経費の申請文から、内容、金額、目的を抜き出してください。
書かれていないことは推測せず、nullにしてください。
""",
    output_schema=Expense,
)


def check_policy(node_input: Expense):
    """承認が必要かどうかは、AIではなくコードで決める。"""
    expense = node_input
    if expense.amount is None or expense.amount <= 0 or not expense.purpose:
        route = "INCOMPLETE"
    elif expense.amount < AUTO_APPROVE_LIMIT:
        route = "AUTO"
    else:
        route = "NEEDS_APPROVAL"
    return Event(route=route, state={"expense": expense.model_dump()})


def ask_to_resubmit():
    return Event(message="金額と目的を書いて、もう一度申請してください。")


def auto_approve(ctx: Context):
    expense = ctx.state["expense"]
    return Event(message=f"自動で承認しました：{expense['item']} {expense['amount']:,}円")


def request_approval(ctx: Context):
    expense = ctx.state["expense"]
    yield RequestInput(
        message=(
            f"承認をお願いします。\n内容：{expense['item']}\n"
            f"金額：{expense['amount']:,}円\n目的：{expense['purpose']}\n"
            "「承認」または「却下」と入力してください。"
        ),
        payload=expense,
    )


def record_decision(ctx: Context, node_input: str):
    expense = ctx.state["expense"]
    decision = node_input.strip()
    if decision == "承認":
        return Event(message=f"承認されました：{expense['item']} {expense['amount']:,}円")
    if decision == "却下":
        return Event(message=f"却下されました：{expense['item']}")
    return Event(message=f"「{decision}」では判断できないため、承認していません。")


root_agent = Workflow(
    name="expense_approval",
    edges=[
        ("START", extractor, check_policy),
        (
            check_policy,
            {
                "INCOMPLETE": ask_to_resubmit,
                "AUTO": auto_approve,
                "NEEDS_APPROVAL": request_approval,
            },
        ),
        (request_approval, record_decision),
    ],
)
