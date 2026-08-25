from pathlib import Path

from app.retrieval.loader import KnowledgeBaseLoader
from app.retrieval.validator import KnowledgeBaseValidator


PROJECT_ROOT = Path(__file__).resolve().parents[1]
KNOWLEDGE_BASE = PROJECT_ROOT / ".." / "assignment" / "knowledge-base"


def main():
    loader = KnowledgeBaseLoader(str(KNOWLEDGE_BASE))
    documents = loader.load()

    validator = KnowledgeBaseValidator()
    errors = validator.validate(documents)

    print()
    print("Aster & Row Knowledge Base Validation")
    print("======================================")
    print(f"Documents checked: {len(documents)}")
    print()

    if errors:
        print(f"❌ Validation failed with {len(errors)} error(s):")
        print()

        for error in errors:
            print(f"- {error.document_id}: {error.message}")

        raise SystemExit(1)

    print("✓ All knowledge-base validation checks passed")


if __name__ == "__main__":
    main()