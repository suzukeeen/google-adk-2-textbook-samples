from types import SimpleNamespace

import pytest

from refund_support import tools
from refund_support.agent import needs_approval
from refund_support.plugins import ToolLimitPlugin, mask


@pytest.fixture(autouse=True)
def clear_refunds():
    tools.REFUNDS.clear()


def as_customer(customer_id):
    return SimpleNamespace(state={"customer_id": customer_id})


def test_other_customers_order_is_blocked():
    result = tools.refund("B-200", as_customer("c1"))
    assert result["status"] == "error"
    assert tools.REFUNDS == {}


@pytest.mark.parametrize(
    "order_id, expected",
    [("A-100", False), ("A-101", True), ("B-200", False), ("X-999", False)],
)
def test_needs_approval(order_id, expected):
    assert needs_approval(order_id, as_customer("c1")) is expected


def test_order_is_refunded_only_once():
    assert tools.refund("A-100", as_customer("c1"))["status"] == "success"
    assert tools.refund("A-100", as_customer("c1"))["status"] == "error"


@pytest.mark.parametrize(
    "text, expected",
    [
        ("taro@example.comです", "[メールアドレス]です"),
        ("電話は090-1234-5678", "電話は[電話番号]"),
        ("カードは4111 1111 1111 1111", "カードは[カード番号]"),
        ("注文A-100、机は48000円", "注文A-100、机は48000円"),  # 正常な文は変えない
        ("2027年1月12日に届きました", "2027年1月12日に届きました"),
    ],
)
def test_mask(text, expected):
    assert mask(text) == expected


@pytest.mark.asyncio
async def test_tool_limit():
    plugin, context = ToolLimitPlugin(max_calls=2), SimpleNamespace(state={})
    results = [
        await plugin.before_tool_callback(
            tool=None, tool_args={}, tool_context=context
        )
        for _ in range(3)
    ]
    assert results[:2] == [None, None]
    assert results[2]["status"] == "error"
