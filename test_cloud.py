import asyncio
import json
from types import SimpleNamespace

import pytest

from cloud.call_agent import answer_text
from usage_logger.plugin import UsagePlugin, cost_usd


def event(author="ticket_router", text="引き継ぎます。", **extra):
    return {"author": author, "content": {"parts": [{"text": text}]}, **extra}


def test_only_final_answer_is_shown():
    authors = {"ticket_router"}
    assert answer_text(event(), authors) == "引き継ぎます。"
    # 途中の分類の結果は見せない
    label = event(author="classifier", text='{"label": "BUG"}')
    assert answer_text(label, authors) == ""
    assert answer_text({"author": "ticket_router", "actions": {}}, authors) == ""


def test_cost_includes_thinking():
    usage = SimpleNamespace(
        prompt_token_count=1_000_000,
        candidates_token_count=500_000,
        thoughts_token_count=500_000,
    )
    assert cost_usd(usage, input_price=2, output_price=10) == 12


def test_failed_run_is_logged(caplog):
    plugin = UsagePlugin(input_price=2, output_price=10)
    context = SimpleNamespace(
        invocation_id="i1", app_name="demo", session=SimpleNamespace(id="s1")
    )

    async def fail():
        await plugin.before_run_callback(invocation_context=context)
        await plugin.on_run_error_callback(
            invocation_context=context, error=ValueError()
        )

    asyncio.run(fail())
    assert json.loads(caplog.messages[0])["status"] == "error"
    assert plugin.totals == {}
