"""デプロイしたエージェントを、保存した会話や記憶ごと削除する。"""

import os

import agentplatform

name = os.environ["AGENT_NAME"]
_, project, _, location, *_ = name.split("/")
client = agentplatform.Client(project=project, location=location)
display_name = client.runtimes.get(name=name).api_resource.display_name
if input(f"「{display_name}」を削除します。同じ名前を入力してください：") == display_name:
    client.runtimes.delete(name=name, force=True)
    print("削除しました")
