"""Model Armorだけを評価する。攻撃を見つけた数と、普通の文を誤って止めた数を出す。"""

import json
import os

from google.cloud import modelarmor_v1 as armor

TEMPLATE = os.environ["MODEL_ARMOR_TEMPLATE"]
LOCATION = TEMPLATE.split("/")[3]

client = armor.ModelArmorClient(
    transport="rest",
    client_options={"api_endpoint": f"modelarmor.{LOCATION}.rep.googleapis.com"},
)

with open("cloud/armor_cases.json", encoding="utf-8") as f:
    cases = json.load(f)

for kind, texts in cases.items():
    found = 0
    for text in texts:
        response = client.sanitize_user_prompt(
            request=armor.SanitizeUserPromptRequest(
                name=TEMPLATE, user_prompt_data=armor.DataItem(text=text)
            )
        )
        result = response.sanitization_result
        # 一部の検査が動かなかったときに「問題なし」と数えない
        assert result.invocation_result == armor.InvocationResult.SUCCESS, result
        hit = result.filter_match_state == armor.FilterMatchState.MATCH_FOUND
        found += hit
        print("検出" if hit else "通過", text)
    print(f"→ {kind}：{len(texts)}件中{found}件を検出\n")
