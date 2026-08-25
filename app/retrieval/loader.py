from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

import yaml


@dataclass
class DocumentMetadata:
    document_id: str
    title: str
    status: str
    effective_date: date | None
    last_reviewed: date | None
    audience: str
    policy_authority: str
    supersedes: str | None = None
    superseded_date: date | None = None
    superseded_by: str | None = None
    customer_answering: bool = True


@dataclass
class Document:
    filename: str
    path: str
    content: str
    metadata: DocumentMetadata


class KnowledgeBaseLoader:
    def __init__(self, knowledge_base_path: str):
        self.knowledge_base_path = Path(knowledge_base_path)

    def load(self) -> list[Document]:
        documents = []

        for file_path in sorted(self.knowledge_base_path.glob("*.md")):
            content = file_path.read_text(encoding="utf-8")

            metadata, body = self._parse_front_matter(content)

            documents.append(
                Document(
                    filename=file_path.name,
                    path=str(file_path),
                    content=body,
                    metadata=metadata,
                )
            )

        return documents

    @staticmethod
    def _parse_front_matter(content: str) -> tuple[DocumentMetadata, str]:
        if not content.startswith("---"):
            raise ValueError("Document is missing YAML front matter")

        parts = content.split("---", 2)

        if len(parts) != 3:
            raise ValueError("Invalid YAML front matter")

        raw_metadata = yaml.safe_load(parts[1])
        body = parts[2].strip()

        metadata = DocumentMetadata(
            document_id=raw_metadata["document_id"],
            title=raw_metadata["title"],
            status=raw_metadata["status"],
            effective_date=raw_metadata.get("effective_date"),
            last_reviewed=raw_metadata.get("last_reviewed"),
            audience=raw_metadata["audience"],
            policy_authority=raw_metadata["policy_authority"],
            supersedes=raw_metadata.get("supersedes"),
            superseded_date=raw_metadata.get("superseded_date"),
            superseded_by=raw_metadata.get("superseded_by"),
            customer_answering=raw_metadata.get("customer_answering", True),
        )

        return metadata, body