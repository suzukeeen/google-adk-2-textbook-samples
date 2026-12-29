"""このサンプルで作ったコーパスだけを削除する。"""

import os

import agentplatform

client = agentplatform.Client(
    project=os.environ["GOOGLE_CLOUD_PROJECT"], location="us-central1"
)
for corpus in list(client.rag.list_corpora().rag_corpora or []):
    if corpus.display_name != "shop-manual":
        continue
    for file in list(client.rag.list_files(name=corpus.name).rag_files or []):
        client.rag.delete_file(name=file.name)
    client.rag.delete_corpus(name=corpus.name)
    print("削除しました：", corpus.name)
