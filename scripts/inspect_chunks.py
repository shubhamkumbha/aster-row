from pathlib import Path

from app.retrieval.chunker import MarkdownChunker
from app.retrieval.loader import KnowledgeBaseLoader


PROJECT_ROOT = Path(__file__).resolve().parents[1]
KNOWLEDGE_BASE = PROJECT_ROOT / ".." / "assignment" / "knowledge-base"


def main():
    loader = KnowledgeBaseLoader(str(KNOWLEDGE_BASE))
    documents = loader.load()

    chunker = MarkdownChunker()

    print()
    print("Aster & Row Chunk Inspection")
    print("============================")
    print()

    total_chunks = 0

    for document in documents:
        chunks = chunker.chunk(document)
        total_chunks += len(chunks)

        print(f"{document.filename}")
        print(f"  Document ID: {document.metadata.document_id}")
        print(f"  Chunks: {len(chunks)}")

        for chunk in chunks:
            print(f"    - {chunk.chunk_id}")
            print(f"      Section: {chunk.section}")
            print(f"      Characters: {len(chunk.content)}")

        print()

    print(f"Total chunks: {total_chunks}")


if __name__ == "__main__":
    main()