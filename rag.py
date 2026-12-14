"""Extractive retrieval-augmented QA over the assigned X9 manual."""
import hashlib
import json
import os
import re
import sys
from functools import lru_cache
from pathlib import Path

import chromadb
from chromadb.config import Settings
from pypdf import PdfReader
from sklearn.feature_extraction.text import HashingVectorizer

ROOT = Path(__file__).resolve().parent
PDF = Path(os.getenv("X9_PDF", ROOT / "aerovantage_x9_drone_manual_50p.pdf"))
DB = Path(os.getenv("X9_DB", ROOT / ".chroma"))
ENCODER = HashingVectorizer(n_features=4096, alternate_sign=False, ngram_range=(1, 2),
                            token_pattern=r"(?u)\b\w+\b", norm="l2")
NUMBERS = dict(zip("zero one two three four five six seven eight nine".split(), "0123456789"))
STOP = set("""the a an of on at for to does what is in by and how who which be can it
used x9 aerovantage indicate with when its as are i do if my this that""".split())


def tokens(text):
    words = re.findall(r"x9|[a-z]+|\d+(?:\.\d+)?", text.lower())
    return [NUMBERS.get(w, w) for w in words if w not in STOP]


def embed(texts):
    normalized = [" ".join(tokens(t)) for t in texts]
    return ENCODER.transform(normalized).toarray().astype("float32")


def chunks():
    """Keep wrapped lines together, splitting at numbered clauses and list items."""
    reader = PdfReader(PDF)
    if len(reader.pages) != 50:
        raise ValueError("Expected the 50-page AeroVantage X9 manual")
    for page, pdf_page in enumerate(reader.pages, 1):
        text = pdf_page.extract_text()
        if "AeroVantage X9" not in text or "====" not in text:
            raise ValueError(f"Unexpected manual layout on page {page}")
        body = re.split(r"={5,}", text, maxsplit=1)[1]
        body = re.sub(r"^\s*SECTION [^\n]+\n", "", body)
        body = re.split(r"\n\s*(?:Operational Compliance Note|Page \d+ of)", body)[0]
        parts = re.split(r"\n(?=- |\d+\. )", body.strip())
        rows = [" ".join(part.removeprefix("- ").split()) for part in parts]
        for i in range(len(rows)):
            yield f"p{page:02}-c{i+1:02}", page, "\n".join(rows[i:i+2])


@lru_cache(maxsize=1)
def index():
    digest = hashlib.sha256(PDF.read_bytes()).hexdigest()
    if digest not in {
        "4b6e347ace1a80f80d0c1f4374e8ee56f9957ee9f4adbf4028cdaf739c69b2ee",
        "231ddba4668ab657db79b9a992c1d0fe70036296989c2e128356d37d807114eb",
    }:
        raise ValueError("Please supply the original, unmodified assessment PDF")
    client = chromadb.PersistentClient(path=str(DB), settings=Settings(anonymized_telemetry=False))
    collection = client.get_or_create_collection(
        name="x9-v2-" + digest[:16], embedding_function=None,
        metadata={"hnsw:space": "cosine", "ready": False})
    if not collection.metadata.get("ready") or collection.count() != collection.metadata.get("size"):
        ids, pages, docs = zip(*chunks())
        collection.upsert(ids=list(ids), documents=list(docs), embeddings=embed(docs),
                          metadatas=[{"page": p} for p in pages])
        collection.modify(metadata={"ready": True, "size": len(ids)})
    return collection


def answer(question: str) -> dict:
    """Return a PDF excerpt and one-based pages, or an exact abstention."""
    missing = {"answer": "[not found]", "sources": []}
    query = set(tokens(question))
    if not query:
        return missing
    hits = index().query(query_embeddings=embed([question]), n_results=10)
    best = 0
    result = missing
    for doc, meta in zip(hits["documents"][0], hits["metadatas"][0]):
        for row in doc.splitlines():
            for sentence in re.split(r"(?<=[.!?])\s+", row):
                terms = set(tokens(sentence))
                common = query & terms
                if len(common) < 2 or len(common) / len(query) < 0.5:
                    continue
                if any(t[0].isdigit() and t not in terms for t in query):
                    continue
                score = len(common) / (len(terms) + 10) ** 0.25
                if score > best:
                    best = score
                    result = {"answer": sentence, "sources": [meta["page"]]}
    return result


if __name__ == "__main__":
    print(json.dumps(answer(" ".join(sys.argv[1:])), indent=2))
