from google.adk import Agent, Context, Event, Workflow
from google.adk.workflow import node
from pydantic import BaseModel, Field

MODEL = "gemini-3.8-flash"
MAX_REVISIONS = 3
MIN_LENGTH, MAX_LENGTH = 60, 200
BANNED_WORDS = ["業界初", "絶対", "必ず", "No.1", "最高"]


class Review(BaseModel):
    approved: bool = Field(description="直す点がなければtrue")
    comments: list[str] = Field(description="直してほしい点。なければ空にする")


writer = Agent(
    name="writer",
    model=MODEL,
    instruction="""
社内報の記事を書く担当者です。依頼に書かれた事実だけを使ってください。
修正の指示があるときは、指摘された点だけを直してください。
見出しや前置きは付けず、記事の本文だけを出力してください。
""",
)

reviewer = Agent(
    name="reviewer",
    model=MODEL,
    instruction="""
社内報の編集者です。依頼と記事を比べ、次の点だけを確認してください。
- 依頼にない事実や数字が加わっていないか
- 依頼にある日付、場所、申込方法が抜けていないか
- 初めて読む人にわからない言葉がないか
表現の好みでは不合格にしないでください。
""",
    output_schema=Review,
)


def check_rules(article: str) -> list[str]:
    """文字数と禁止表現は、AIではなくコードで確認する。"""
    comments = []
    if not MIN_LENGTH <= len(article) <= MAX_LENGTH:
        comments.append(
            f"現在{len(article)}字です。{MIN_LENGTH}〜{MAX_LENGTH}字にしてください"
        )
    for word in BANNED_WORDS:
        if word in article:
            comments.append(f"「{word}」は使わないでください")
    return comments


@node(rerun_on_resume=True)
async def write_and_review(ctx: Context, node_input: str):
    request = node_input
    article = await ctx.run_node(writer, node_input=f"依頼：{request}")

    for revision in range(MAX_REVISIONS + 1):
        comments = check_rules(article)
        if not comments:
            review = await ctx.run_node(
                reviewer, node_input=f"依頼：{request}\n\n記事：{article}"
            )
            review = Review.model_validate(review)
            if review.approved:
                yield Event(message=article, state={"revisions": revision})
                return
            comments = review.comments or ["依頼と見比べて、間違いや抜けを直してください"]
        if revision == MAX_REVISIONS:
            break
        article = await ctx.run_node(
            writer,
            node_input=(
                f"依頼：{request}\n\n今の記事：{article}\n\n"
                "修正の指示：\n- " + "\n- ".join(comments)
            ),
        )

    yield Event(
        message=(
            f"{MAX_REVISIONS}回直しましたが、合格しませんでした。"
            "担当者が確認してください。\n"
            f"残った指摘：{'、'.join(comments)}\n\n{article}"
        ),
        state={"revisions": MAX_REVISIONS},
    )


root_agent = Workflow(
    name="article_writer",
    edges=[("START", write_and_review)],
)
