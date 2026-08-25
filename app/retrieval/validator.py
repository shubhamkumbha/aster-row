from dataclasses import dataclass

from app.retrieval.loader import Document


VALID_STATUSES = {"active", "superseded", "draft"}
VALID_AUDIENCES = {"customer", "internal"}
VALID_AUTHORITIES = {"official", "none"}


@dataclass
class ValidationError:
    document_id: str
    message: str


class KnowledgeBaseValidator:
    def validate(self, documents: list[Document]) -> list[ValidationError]:
        errors: list[ValidationError] = []

        self._validate_unique_ids(documents, errors)
        self._validate_metadata(documents, errors)
        self._validate_relationships(documents, errors)

        return errors

    def _validate_unique_ids(
        self,
        documents: list[Document],
        errors: list[ValidationError],
    ) -> None:
        seen_ids: set[str] = set()

        for document in documents:
            document_id = document.metadata.document_id

            if document_id in seen_ids:
                errors.append(
                    ValidationError(
                        document_id=document_id,
                        message="Duplicate document_id",
                    )
                )

            seen_ids.add(document_id)

    def _validate_metadata(
        self,
        documents: list[Document],
        errors: list[ValidationError],
    ) -> None:
        for document in documents:
            metadata = document.metadata

            if metadata.status not in VALID_STATUSES:
                errors.append(
                    ValidationError(
                        document_id=metadata.document_id,
                        message=f"Invalid status: {metadata.status}",
                    )
                )

            if metadata.audience not in VALID_AUDIENCES:
                errors.append(
                    ValidationError(
                        document_id=metadata.document_id,
                        message=f"Invalid audience: {metadata.audience}",
                    )
                )

            if metadata.policy_authority not in VALID_AUTHORITIES:
                errors.append(
                    ValidationError(
                        document_id=metadata.document_id,
                        message=(
                            "Invalid policy_authority: "
                            f"{metadata.policy_authority}"
                        ),
                    )
                )

    def _validate_relationships(
        self,
        documents: list[Document],
        errors: list[ValidationError],
    ) -> None:
        document_ids = {
            document.metadata.document_id
            for document in documents
        }

        for document in documents:
            metadata = document.metadata

            if metadata.supersedes:
                if metadata.supersedes not in document_ids:
                    errors.append(
                        ValidationError(
                            document_id=metadata.document_id,
                            message=(
                                f"supersedes unknown document: "
                                f"{metadata.supersedes}"
                            ),
                        )
                    )

            if metadata.superseded_by:
                if metadata.superseded_by not in document_ids:
                    errors.append(
                        ValidationError(
                            document_id=metadata.document_id,
                            message=(
                                f"superseded_by unknown document: "
                                f"{metadata.superseded_by}"
                            ),
                        )
                    )