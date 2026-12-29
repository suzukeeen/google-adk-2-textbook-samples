import asyncio

from dotenv import load_dotenv
from google.adk.runners import InMemoryRunner
from google.genai import types

from gift_concierge.agent import root_agent

load_dotenv("gift_concierge/.env")
APP_NAME = "gift_concierge"


async def main():
    runner = InMemoryRunner(agent=root_agent, app_name=APP_NAME)

    async def talk(user_id: str, *messages: str):
        """新しい会話を始め、発言を順に送る。"""
        session = await runner.session_service.create_session(
            app_name=APP_NAME, user_id=user_id
        )
        print(f"\n--- {user_id}の新しい会話")
        for text in messages:
            print("利用者：", text)
            message = types.Content(role="user", parts=[types.Part(text=text)])
            async for event in runner.run_async(
                user_id=user_id, session_id=session.id, new_message=message
            ):
                if event.is_final_response() and event.content:
                    print("回答　：", "".join(p.text or "" for p in event.content.parts))

    await talk(
        "customer_a",
        "母への贈り物を探しています。予算は5000円で、花が好きです。",
        "先月は、父に万年筆を贈って喜ばれました。",
    )
    await talk("customer_a", "条件に合うものを1つだけ提案してください。")  # 条件1
    await talk("customer_a", "以前、父に何を贈ったと話しましたか？")  # 条件2
    await talk("customer_b", "私の予算を覚えていますか？")  # 条件3と4
    await talk("customer_a", "保存した条件を全部忘れてください。")
    await talk("customer_a", "私の予算を覚えていますか？")  # 条件5


asyncio.run(main())
