from pathlib import Path

from app.retrieval.loader import KnowledgeBaseLoader


PROJECT_ROOT = Path(__file__).resolve().parents[1]
KNOWLEDGE_BASE = PROJECT_ROOT / ".." / "assignment" / "knowledge-base"


def main():
    loader = KnowledgeBaseLoader(str(KNOWLEDGE_BASE))
    documents = loader.load()

    print()
    print("Aster & Row Knowledge Base")
    print("==========================")
    print(f"Documents loaded: {len(documents)}")
    print()

    for document in documents:
        metadata = document.metadata

        print(f"- {document.filename}")
        print(f"  ID: {metadata.document_id}")
        print(f"  Status: {metadata.status}")
        print(f"  Audience: {metadata.audience}")
        print(f"  Authority: {metadata.policy_authority}")
        print(f"  Customer answering: {metadata.customer_answering}")
        print()

    print("✓ Knowledge base loaded successfully")


if __name__ == "__main__":
    main()