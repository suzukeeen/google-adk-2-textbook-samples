"""応対マニュアルをRAG Engineに登録する。Serverlessモードはus-central1だけで使える。"""

import os
from pathlib import Path

import agentplatform

PROJECT, LOCATION = os.environ["GOOGLE_CLOUD_PROJECT"], "us-central1"
MODEL = "text-multilingual-embedding-002"  # 日本語に対応
EMBEDDING = f"projects/{PROJECT}/locations/{LOCATION}/publishers/google/models/{MODEL}"

client = agentplatform.Client(project=PROJECT, location=LOCATION)

# プロジェクト全体の設定。最初に行わないと、課金されるSpannerモードになる
client.rag.update_config(
    updated_config={
        "name": f"projects/{PROJECT}/locations/{LOCATION}/ragEngineConfig",
        "rag_managed_db_config": {"serverless": {}},
    }
)

corpus = client.rag.create_corpus(
    rag_corpus={
        "display_name": "shop-manual",
        "vector_db_config": {
            "rag_embedding_model_config": {
                "vertex_prediction_endpoint": {"endpoint": EMBEDDING}
            }
        },
    }
)
# 指定が無視されても、エラーにはならない。使われるモデルを必ず確かめる
used = corpus.vector_db_config.rag_embedding_model_config.vertex_prediction_endpoint
assert used.endpoint.endswith(MODEL), used.endpoint

for path in sorted(Path("manual_search/docs").glob("*.md")):
    client.rag.upload_file(
        corpus_name=corpus.name, path=str(path), display_name=path.name
    )
    print("登録しました：", path.name)

print(f"\nmanual_search/.envに、次の1行を加えてください\nRAG_CORPUS={corpus.name}")
