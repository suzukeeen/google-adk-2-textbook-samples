from google.adk import Agent
from google.adk.agents.callback_context import CallbackContext
from google.adk.tools import ToolContext, load_memory

ALLOWED_KEYS = ("予算", "好み", "避けたいもの")


def remember_preference(key: str, value: str, tool_context: ToolContext) -> dict:
    """次回以降も使う、贈り物選びの条件を保存する。

    Args:
        key: 「予算」「好み」「避けたいもの」のどれか
        value: 保存する内容。短く書く
    """
    if key not in ALLOWED_KEYS:
        return {"status": "error", "message": f"保存できる項目は{ALLOWED_KEYS}だけです"}
    preferences = dict(tool_context.state.get("user:preferences", {}))
    preferences[key] = value
    tool_context.state["user:preferences"] = preferences
    return {"status": "success", "preferences": preferences}


async def forget_preferences(tool_context: ToolContext) -> dict:
    """保存した条件と、その条件を話した過去の会話の記憶を消す。"""
    preferences = tool_context.state.get("user:preferences", {})
    for word in [*ALLOWED_KEYS, *preferences.values()]:
        # 1回の検索で見つかる件数には上限があるので、なくなるまで繰り返す
        while found := (await tool_context.search_memory(word)).memories:
            for memory in found:
                await tool_context.delete_memory(memory.id)
    tool_context.state["user:preferences"] = {}
    return {"status": "success"}


async def save_to_memory(callback_context: CallbackContext):
    """会話が進むたびに、内容を長期の記憶へ渡す。"""
    await callback_context.add_session_to_memory()


root_agent = Agent(
    name="gift_concierge",
    model="gemini-3.8-flash",
    description="好みを覚えて、贈り物を提案する相談員",
    instruction="""
贈り物を提案する相談員です。日本語で簡潔に答えてください。

保存されている条件：{user:preferences?}

- 予算、好み、避けたいものを聞いたら、remember_preferenceで保存する
- 「忘れて」と頼まれたら、forget_preferencesを使う
- 以前の会話の内容を聞かれたら、load_memoryで探す。検索語は文章にせず、「父 贈り物」のように単語を空白で区切る
- load_memoryで見つからなければ、覚えていないと伝える
""",
    tools=[remember_preference, forget_preferences, load_memory],
    after_agent_callback=save_to_memory,
)
