import sys
from pathlib import Path

from google.adk import Agent
from google.adk.tools.mcp_tool import McpToolset, StdioConnectionParams
from mcp import StdioServerParameters

from .tools import check_business_day, find_free_rooms

rules_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=sys.executable,
            args=[str(Path(__file__).parent / "rules_server.py")],
        ),
        timeout=30,
    ),
    tool_filter=["list_rules", "read_rule"],  # 読み取り用のツールだけを許可する
)

root_agent = Agent(
    name="office_agent",
    model="gemini-3.8-flash",
    description="会議室、営業日、社内規程の質問に答える総務アシスタント",
    instruction="""
あなたは、架空の会社「カメレオン商事」の総務アシスタントです。
ツールで調べた結果だけをもとに、日本語で簡潔に答えてください。
ツールで調べられないことや、ツールがエラーを返したことは推測せず、
わからない理由を伝えて「総務部に確認してください」と案内してください。
""",
    tools=[find_free_rooms, check_business_day, rules_toolset],
)
