"""デプロイしたエージェントを呼び出し、最後の回答だけを表示する。"""

import asyncio
import os
import sys

import agentplatform


def answer_text(event: dict, authors: set[str]) -> str:
    """利用者に見せてよい担当の文章だけを取り出す。"""
    if event.get("partial") or event.get("author") not in authors:
        return ""
    parts = (event.get("content") or {}).get("parts") or []
    return "".join(p.get("text") or "" for p in parts if not p.get("thought"))


async def main(user_id: str, messages: list[str]):
    # projects/プロジェクト/locations/リージョン/reasoningEngines/番号
    name = os.environ["AGENT_NAME"]
    # 回答を見せてよい担当の名前。カンマで区切る
    authors = set(os.environ["AGENT_AUTHORS"].split(","))
    _, project, _, location, *_ = name.split("/")
    client = agentplatform.Client(project=project, location=location)
    agent = client.runtimes.get(name=name)
    # 本番では、ログインを確認した自社のサーバーが、お客さまの番号を設定する
    customer_id = os.environ.get("CUSTOMER_ID")
    state = {"customer_id": customer_id} if customer_id else None
    session = await agent.async_create_session(user_id=user_id, state=state)
    for message in messages:
        print("利用者：", message)
        async for event in agent.async_stream_query(
            user_id=user_id, session_id=session["id"], message=message
        ):
            if text := answer_text(event, authors):
                print("回答　：", text)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2:]))
