from dataclasses import dataclass

from app.retrieval.loader import Document, DocumentMetadata


@dataclass
class DocumentChunk:
    chunk_id: str
    document_id: str
    filename: str
    title: str
    section: str | None
    content: str
    metadata: DocumentMetadata


class MarkdownChunker:
    def chunk(
        self,
        document: Document,
    ) -> list[DocumentChunk]:

        lines = document.content.splitlines()

        chunks: list[DocumentChunk] = []

        current_section: str | None = None
        current_content: list[str] = []

        def flush_chunk():
            if not current_content:
                return

            content = "\n".join(
                current_content
            ).strip()

            if not content:
                return

            section_slug = self._slugify(
                current_section or "general"
            )

            chunk_id = (
                f"{document.metadata.document_id}:"
                f"{section_slug}:"
                f"{len(chunks) + 1}"
            )

            chunks.append(
                DocumentChunk(
                    chunk_id=chunk_id,
                    document_id=(
                        document.metadata.document_id
                    ),
                    filename=document.filename,
                    title=document.metadata.title,
                    section=current_section,
                    content=content,
                    metadata=document.metadata,
                )
            )

        for line in lines:

            if (
                line.startswith("# ")
                or line.startswith("## ")
            ):
                flush_chunk()

                current_content = []

                if line.startswith("## "):
                    current_section = line[3:].strip()

                else:
                    current_section = line[2:].strip()

                continue

            current_content.append(line)

        flush_chunk()

        return chunks

    @staticmethod
    def _slugify(value: str) -> str:
        return (
            value.lower()
            .strip()
            .replace(" ", "-")
            .replace("/", "-")
        )