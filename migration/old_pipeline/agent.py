from google.adk.agents import LlmAgent, SequentialAgent

summarizer = LlmAgent(
    name="summarizer",
    model="gemini-3.8-flash",
    instruction="お客さまの声を、1文で要約してください。",
    output_key="summary",
)
writer = LlmAgent(
    name="writer",
    model="gemini-3.8-flash",
    instruction="次の要約への返信を、2文以内で書いてください。\n要約：{summary}",
)

root_agent = SequentialAgent(name="old_pipeline", sub_agents=[summarizer, writer])
