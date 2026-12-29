from google.adk import Agent

root_agent = Agent(
    name="ticket_classifier",
    model="gemini-3.8-flash",
    instruction=(
        "問い合わせをBUG、BILLING、GENERAL、HUMANのどれかに分類し、"
        "その単語だけを答えてください。"
    ),
)
