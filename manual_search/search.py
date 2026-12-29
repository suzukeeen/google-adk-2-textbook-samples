import math
import os
from collections import Counter
from functools import cache
from pathlib import Path

DOCS = Path(__file__).parent / "docs"


def search(query: str, top_k: int = 3) -> list[dict]:
    """マニュアルから関係の深い部分を探す。RAG_CORPUSがあればRAG Engineを使う。"""
    corpus = os.environ.get("RAG_CORPUS")
    return search_rag(corpus, query, top_k) if corpus else search_local(query, top_k)


def search_rag(corpus: str, query: str, top_k: int) -> list[dict]:
    from google.genai.types import RagRetrievalConfig, VertexRagStore

    response = rag_client(corpus).rag.retrieve_contexts(
        vertex_rag_store=VertexRagStore(rag_resources=[{"rag_corpus": corpus}]),
        query={"text": query, "rag_retrieval_config": RagRetrievalConfig(top_k=top_k)},
    )
    contexts = response.contexts.contexts or [] if response.contexts else []
    return [{"source": c.source_display_name, "text": c.text} for c in contexts]


@cache
def rag_client(corpus: str):
    import agentplatform

    # projects/プロジェクト/locations/リージョン/ragCorpora/番号
    _, project, _, location, *_ = corpus.split("/")
    return agentplatform.Client(project=project, location=location)


def search_local(query: str, top_k: int) -> list[dict]:
    """同じ2文字の並びが多い順に並べる、簡単な検索。"""
    chunks = load_chunks()
    counts = Counter(pair for chunk in chunks for pair in pairs(chunk["text"]))

    def score(chunk: dict) -> float:
        common = pairs(query) & pairs(chunk["text"])
        return sum(math.log(1 + len(chunks) / counts[pair]) for pair in common)

    ranked = sorted(chunks, key=score, reverse=True)
    return [chunk for chunk in ranked[:top_k] if score(chunk) > 0]


def pairs(text: str) -> set[str]:
    return {text[i : i + 2] for i in range(len(text) - 1)}


@cache
def load_chunks() -> list[dict]:
    """マニュアルを、見出し（##）ごとに分ける。"""
    chunks = []
    for path in sorted(DOCS.glob("*.md")):
        title, *sections = path.read_text(encoding="utf-8").split("\n## ")
        for section in sections:
            text = f"{title.strip()}\n## {section.strip()}"
            chunks.append({"source": path.name, "text": text})
    return chunks
