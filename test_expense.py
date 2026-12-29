import pytest
from google.adk.runners import InMemoryRunner
from google.genai import types

from expense_approval.agent import Expense, check_policy, root_agent


@pytest.mark.parametrize(
    "amount, purpose, expected",
    [
        (9_999, "来客用", "AUTO"),
        (10_000, "来客用", "NEEDS_APPROVAL"),
        (None, "来客用", "INCOMPLETE"),
        (5_000, None, "INCOMPLETE"),
        (-500, "来客用", "INCOMPLETE"),
    ],
)
def test_check_policy(amount, purpose, expected):
    expense = Expense(item="お茶", amount=amount, purpose=purpose)
    assert check_policy(expense).actions.route == expected


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "reply, expected",
    [("承認", "承認されました"), ("却下", "却下されました"), ("いいよ", "承認していません")],
)
async def test_pause_and_resume(reply, expected):
    runner = InMemoryRunner(agent=root_agent, app_name="expense_approval")
    session = await runner.session_service.create_session(
        app_name="expense_approval", user_id="test"
    )

    async def send(part):
        message = types.Content(role="user", parts=[part])
        return [
            event
            async for event in runner.run_async(
                user_id="test", session_id=session.id, new_message=message
            )
        ]

    # 1回目：申請すると、承認待ちで止まる
    events = await send(types.Part(text="展示会で使うノートPCを15万円で買いたいです。"))
    calls = [c for e in events for c in e.get_function_calls()]
    assert [c.name for c in calls] == ["adk_request_input"]

    # 2回目：承認者の返事を渡すと、続きから進む
    events = await send(
        types.Part(
            function_response=types.FunctionResponse(
                id=calls[0].id, name=calls[0].name, response={"result": reply}
            )
        )
    )
    assert expected in events[-1].content.parts[0].text
