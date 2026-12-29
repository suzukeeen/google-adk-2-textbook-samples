from google.adk import Agent, Workflow

summarizer = Agent(
    name="summarizer",
    model="gemini-3.8-flash",
    instruction="お客さまの声を、1文で要約してください。",
)
writer = Agent(
    name="writer",
    model="gemini-3.8-flash",
    instruction="渡された要約への返信を、2文以内で書いてください。",
)

root_agent = Workflow(name="new_pipeline", edges=[("START", summarizer, writer)])
