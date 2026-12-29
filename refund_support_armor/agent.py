import os

from google.adk.apps import App
from google.adk.integrations.model_armor import ModelArmorConfig, ModelArmorPlugin

from refund_support.agent import root_agent
from refund_support.plugins import PersonalInfoPlugin, ToolLimitPlugin

# projects/プロジェクト/locations/リージョン/templates/テンプレート名
TEMPLATE = os.environ["MODEL_ARMOR_TEMPLATE"]
BLOCKED = "申し訳ありません。このご依頼にはお答えできません。"

app = App(
    name="refund_support_armor",
    root_agent=root_agent,
    plugins=[
        ModelArmorPlugin(
            config=ModelArmorConfig(
                prompt_template_name=TEMPLATE,
                response_template_name=TEMPLATE,
                tool_output_template_name=TEMPLATE,
                input_blocked_message=BLOCKED,
                output_blocked_message=BLOCKED,
                tool_output_blocked_message="安全を確認できない内容のため、表示できません",
            )
        ),
        # 回答を必ず書き換えるので、Model Armorより後に置く
        PersonalInfoPlugin(),
        ToolLimitPlugin(),
    ],
)
