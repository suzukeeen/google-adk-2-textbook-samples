import re

from google.adk.plugins import BasePlugin
from google.genai import types

PATTERNS = {
    "メールアドレス": re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", re.ASCII),
    "カード番号": re.compile(r"(?<!\d)(?:\d[ -]?){13,15}\d(?!\d)"),
    "電話番号": re.compile(r"(?<!\d)0\d{1,4}-?\d{1,4}-?\d{4}(?!\d)"),
}


def mask(text: str) -> str:
    """個人情報を、種類がわかる印に置き換える。"""
    for name, pattern in PATTERNS.items():
        text = pattern.sub(f"[{name}]", text)
    return text


def mask_content(content: types.Content) -> types.Content:
    parts = [
        part.model_copy(update={"text": mask(part.text)}) if part.text else part
        for part in content.parts or []
    ]
    return content.model_copy(update={"parts": parts})


class PersonalInfoPlugin(BasePlugin):
    """利用者の入力とAIの回答から、個人情報を取り除く。"""

    def __init__(self):
        super().__init__(name="personal_info")

    async def on_user_message_callback(self, *, invocation_context, user_message):
        return mask_content(user_message)

    async def after_model_callback(self, *, callback_context, llm_response):
        if not llm_response.content:
            return None
        return llm_response.model_copy(
            update={"content": mask_content(llm_response.content)}
        )


class ToolLimitPlugin(BasePlugin):
    """1回の依頼で使えるツールの回数を制限する。"""

    def __init__(self, max_calls: int = 5):
        super().__init__(name="tool_limit")
        self.max_calls = max_calls

    async def before_tool_callback(self, *, tool, tool_args, tool_context):
        count = tool_context.state.get("temp:tool_calls", 0) + 1
        tool_context.state["temp:tool_calls"] = count
        if count > self.max_calls:
            return {"status": "error", "message": "ツールの利用回数が上限に達しました"}
        return None
