import pytest
from google.adk.evaluation.agent_evaluator import AgentEvaluator


@pytest.mark.asyncio
async def test_office_agent():
    await AgentEvaluator.evaluate(
        agent_module="office_agent",
        eval_dataset_file_path_or_dir="office_agent/office.evalset.json",
        num_runs=1,
    )
