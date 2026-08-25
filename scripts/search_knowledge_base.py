from pathlib import Path

from app.retrieval.chunker import MarkdownChunker
from app.retrieval.loader import KnowledgeBaseLoader
from app.retrieval.retriever import LexicalRetriever


PROJECT_ROOT = Path(__file__).resolve().parents[1]

KNOWLEDGE_BASE = (
    PROJECT_ROOT
    / ".."
    / "assignment"
    / "knowledge-base"
)


def build_retriever() -> LexicalRetriever:
    """
    Load all knowledge-base documents,
    convert them into chunks,
    and build the lexical retriever.
    """

    loader = KnowledgeBaseLoader(
        str(KNOWLEDGE_BASE)
    )

    documents = loader.load()

    chunker = MarkdownChunker()

    chunks = []

    for document in documents:
        document_chunks = chunker.chunk(document)
        chunks.extend(document_chunks)

    return LexicalRetriever(chunks)


def main():
    retriever = build_retriever()

    query = input("Ask Aster & Row: ").strip()

    if not query:
        print()
        print("Please enter a question.")
        return

    results = retriever.search(
        query=query,
        top_k=5,
    )

    print()
    print("Search Results")
    print("==============")
    print()

    if not results:
        print("No matching evidence found.")
        return

    for index, result in enumerate(
        results,
        start=1,
    ):
        chunk = result.chunk

        print(
            f"{index}. "
            f"Final: {result.final_score:.3f} | "
            f"Lexical: {result.lexical_score:.3f} | "
            f"Authority: {result.authority_score:.3f}"
        )

        print(
            f"   Document: {chunk.filename}"
        )

        print(
            f"   Section: {chunk.section}"
        )

        print(
            f"   Document ID: {chunk.document_id}"
        )

        print(
            f"   Status: {chunk.metadata.status}"
        )

        print(
            f"   Authority: "
            f"{chunk.metadata.policy_authority}"
        )

        print(
            f"   Audience: "
            f"{chunk.metadata.audience}"
        )

        print(
            f"   Customer answering: "
            f"{chunk.metadata.customer_answering}"
        )

        print()

        print(
            f"   {chunk.content[:500]}"
        )

        print()

        print("-" * 70)


if __name__ == "__main__":
    main()