"""社内規程を提供するMCPサーバー。"""

from mcp.server import MCPServer

mcp = MCPServer("office-rules")

RULES = {
    "備品購入": "1万円以上の備品を購入する場合は、上長の承認が必要。",
    "在宅勤務": "在宅勤務は週3日まで。前日までに上長へ連絡する。",
    "会議室": "会議室の予約は、利用日の2週間前から受け付ける。",
}


@mcp.tool()
def list_rules() -> list[str]:
    """社内規程の名前を一覧で返す。"""
    return list(RULES)


@mcp.tool()
def read_rule(name: str) -> str:
    """社内規程の本文を返す。nameにはlist_rulesで得た名前を指定する。"""
    return RULES.get(name, "該当する規程はありません。list_rulesで名前を確認してください。")


@mcp.tool()
def update_rule(name: str, text: str) -> str:
    """社内規程の本文を書き換える。"""
    RULES[name] = text
    return f"{name}を更新しました。"


if __name__ == "__main__":
    mcp.run()
