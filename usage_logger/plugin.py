import json
import logging

from google.adk.plugins import BasePlugin

logger = logging.getLogger("usage")


def cost_usd(usage, input_price: float, output_price: float) -> float:
    """料金の目安。単価は100万トークンあたりのドル。考えるためのトークンも出力に数える。"""
    output = (usage.candidates_token_count or 0) + (usage.thoughts_token_count or 0)
    return (
        (usage.prompt_token_count or 0) * input_price + output * output_price
    ) / 1_000_000


class UsagePlugin(BasePlugin):
    """1回の依頼で使った回数と料金の目安を、1行のログに残す。会話の内容は書かない。"""

    def __init__(self, input_price: float, output_price: float):
        super().__init__(name="usage")
        self.prices = (input_price, output_price)
        self.totals = {}

    async def before_run_callback(self, *, invocation_context):
        self.totals[invocation_context.invocation_id] = {
            "model_calls": 0,
            "tool_errors": 0,
            "cost_usd": 0.0,
        }

    async def after_model_callback(self, *, callback_context, llm_response):
        usage = llm_response.usage_metadata
        if usage and not llm_response.partial:
            total = self.totals[callback_context.invocation_id]
            total["model_calls"] += 1
            total["cost_usd"] += cost_usd(usage, *self.prices)

    async def after_tool_callback(self, *, tool, tool_args, tool_context, result):
        if isinstance(result, dict) and result.get("status") == "error":
            self.totals[tool_context.invocation_id]["tool_errors"] += 1

    async def after_run_callback(self, *, invocation_context):
        self.write(invocation_context, "ok")

    async def on_run_error_callback(self, *, invocation_context, error):
        self.write(invocation_context, "error")

    def write(self, invocation_context, status):
        total = self.totals.pop(invocation_context.invocation_id, None)
        if total is None:
            return
        total["cost_usd"] = round(total["cost_usd"], 6)
        entry = {
            "message": "agent_usage",
            "app": invocation_context.app_name,
            "session_id": invocation_context.session.id,
            "status": status,
            **total,
        }
        logger.warning(json.dumps(entry, ensure_ascii=False))
