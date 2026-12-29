# Google ADK 2系の教科書 サンプルコード

Zennの本『Google ADK 2系の教科書 — 評価しながら作るAIエージェント』のサンプルコードです。Googleの公式サンプルではありません。

ADK 2.17.1と`gemini-3.8-flash`で動作を確認しています。Python 3.11以上が必要です。

## 準備

```bash
git clone https://github.com/suzukeeen/google-adk-2-textbook-samples.git
cd google-adk-2-textbook-samples
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windowsでは、4行目を`.venv\Scripts\Activate.ps1`に置き換えてください。第15章以降は、`requirements.txt`の代わりに`requirements-cloud.txt`を使います。

次に、動かしたいサンプルのフォルダに`.env`を作ります。たとえば`first_agent/.env`です。Gemini APIを使う場合は、次のように書きます。

```text
GOOGLE_GENAI_USE_ENTERPRISE=0
GOOGLE_API_KEY=自分のAPIキー
```

Google Cloudを使う場合は、`gcloud auth application-default login`でログインし、次のように書きます。

```text
GOOGLE_GENAI_USE_ENTERPRISE=1
GOOGLE_CLOUD_PROJECT=自分のプロジェクトID
GOOGLE_CLOUD_LOCATION=global
```

`.env`は`.gitignore`に登録済みです。APIキーをGitHubに公開しないでください。

## 動かす

コマンドは、すべてこのフォルダで実行します。

```bash
# 会話する
adk run first_agent "会議室はいつから予約できますか？"

# 評価する
python -m google.adk.cli eval ticket_router ticket_router/tickets.evalset.json \
  --config_file_path ticket_router/test_config.json

# AIを使わないテスト
pytest -q test_guardrails.py test_expense.py -k "not pause_and_resume"
```

会話と評価ではGeminiを呼び出すため、料金がかかる場合があります。

## 章とフォルダの対応

第1、5、14章には、サンプルコードがありません。

| 章 | 内容 | フォルダ、ファイル |
|---|---|---|
| 2 | 最初のエージェント | `first_agent/` |
| 3 | 社内データや外部APIにつなぐ | `office_agent/` |
| 4 | 評価の始め方 | `office_agent/`、`conftest.py`、`test_office.py` |
| 6 | 問い合わせの振り分け | `ticket_router/` |
| 7 | 複数の観点での調査 | `tool_research/` |
| 8 | 記事の作成と見直し | `article_writer/` |
| 9 | 人の承認 | `expense_approval/`、`test_expense.py` |
| 10 | エージェントのチーム | `proposal_team/` |
| 11 | 記憶 | `gift_concierge/`、`check_memory.py` |
| 12 | ガードレール | `refund_support/`、`test_guardrails.py` |
| 13 | 評価を続ける | `synth_cases.py`、`ticket_classifier/`、`gift_concierge/`の評価データ、`ci/agent-tests.yml` |
| 15 | 社内文書の検索 | `manual_search/`、`check_search.py`、`cloud/setup_rag.py`、`cloud/delete_rag.py` |
| 16 | Agent Runtimeへのデプロイ | `cloud/call_agent.py`、`cloud/delete_agent.py`、`cloud/forget_user.py` |
| 17 | Model Armor | `refund_support_armor/`、`cloud/check_armor.py`、`test_armor.py` |
| 18 | 監視と運用 | `usage_logger/`、`test_cloud.py`、`ci/deploy.yml` |
| 19 | 総合演習と移行 | `support_desk/`、`migration/` |

## 注意

- 第15章以降は、Google Cloudの料金がかかります。使い終わったら、本文の手順で削除してください。
- `ci/`の設定は、このままでは動きません。使うときは、自分のリポジトリの`.github/workflows/`にコピーしてください。`ci/deploy.yml`は構文だけを確認しており、実際のデプロイは試していません。
- 会社、製品、注文、事例などは、すべて架空のものです。「カメレオン商事」「タスクリーフ」は、似た名前の実在の会社や製品とは関係ありません。
- 学習用のサンプルです。業務で使う前に、認証、権限、データの保存方法などを見直してください。

## ライセンス

このリポジトリのコードとデータは、[Apache License 2.0](LICENSE)で利用できます。本の文章は対象外です。
