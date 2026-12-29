"""Memory Bankから、1人の利用者の記憶をすべて消す。"""

import json
import os
import sys

import agentplatform

name = os.environ["AGENT_NAME"]
_, project, _, location, *_ = name.split("/")
client = agentplatform.Client(project=project, location=location)
operation = client.memory_banks.memories.purge(
    name=name,
    filter=f"scope.user_id={json.dumps(sys.argv[1])}",
    force="--yes" in sys.argv,  # 付けなければ、件数を数えるだけ
    config={"wait_for_completion": True},
)
print("対象の件数：", operation.response.purge_count or 0)
