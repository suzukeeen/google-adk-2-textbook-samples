"""pytestの開始時に、認証情報を読み込む。"""

from pathlib import Path

from dotenv import load_dotenv

for env_file in Path(__file__).parent.glob("*/.env"):
    load_dotenv(env_file)
