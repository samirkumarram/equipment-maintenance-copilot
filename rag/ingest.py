import argparse
import json
from collections.abc import Sequence
from pathlib import Path

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from database.models import Document, DocumentChunk
from database.session import SessionLocal
from rag.chunking import chunk_text
from rag.embeddings import generate_embeddings
from rag.schemas import DocumentSeed


def ingest_document_metadata(documents: Sequence[DocumentSeed], db: Session) -> tuple[int, int]:
    inserted = 0
    skipped = 0

    try:
        for document in documents:
            existing = db.scalar(
                select(Document).where(
                    Document.title == document.title,
                    Document.plant == document.plant,
                    Document.section == document.section,
                )
            )

            if existing is not None:
                skipped += 1
                continue

            document_data = document.model_dump(exclude={"content"})
            db.add(Document(**document_data))
            db.flush()

            inserted += 1

        db.commit()

    except Exception:
        db.rollback()
        raise

    return inserted, skipped


def ingest_document_chunks(
    documents: Sequence[DocumentSeed], db: Session, refresh: bool = False
) -> tuple[int, int]:
    inserted_chunks = 0
    skipped_documents = 0

    try:
        for seed in documents:
            document = db.scalar(
                select(Document).where(
                    Document.title == seed.title,
                    Document.plant == seed.plant,
                    Document.section == seed.section,
                )
            )

            if document is None:
                raise ValueError(
                    f"Document metadata not found for '{seed.title}'. "
                    "Ingest document metadata first."
                )

            existing_chunk = db.scalar(
                select(DocumentChunk.id).where(DocumentChunk.document_id == document.id).limit(1)
            )

            if existing_chunk is not None:
                if not refresh:
                    skipped_documents += 1
                    continue

                db.execute(
                    delete(DocumentChunk).where(DocumentChunk.document_id == document.id)
                )

            chunks = chunk_text(seed.content)

            if not chunks:
                raise ValueError(f"Document '{seed.title}' contains no usable text.")

            embeddings = generate_embeddings(chunks)

            if len(embeddings) != len(chunks):
                raise ValueError(f"Embedding count does not match chunk count for '{seed.title}'.")

            document_chunks = [
                DocumentChunk(
                    document_id=document.id, chunk_index=index, content=chunk, embedding=embedding
                )
                for index, (chunk, embedding) in enumerate(zip(chunks, embeddings, strict=True))
            ]

            db.add_all(document_chunks)
            db.flush()

            inserted_chunks += len(document_chunks)

        db.commit()

    except Exception:
        db.rollback()
        raise

    return inserted_chunks, skipped_documents



def load_seed_documents(
    manifest_path: Path, documents_dir: Path
) -> list[DocumentSeed]:
    """Load and validate document metadata and Markdown content from the seed manifest."""
    entries = json.loads(manifest_path.read_text(encoding="utf-8"))

    if not isinstance(entries, list):
        raise TypeError("Document seed manifest must contain a JSON list.")

    documents = []

    for entry in entries:
        if not isinstance(entry, dict) or "content_file" not in entry:
            raise ValueError("Each seed entry must contain a content_file field.")

        content_path = (documents_dir / entry["content_file"]).resolve()

        if not content_path.is_relative_to(documents_dir.resolve()):
            raise ValueError("Document content path must remain inside data/documents.")

        if not content_path.is_file():
            raise FileNotFoundError(f"Document content file not found: {content_path}")

        seed_data = {key: value for key, value in entry.items() if key != "content_file"}
        seed_data["content"] = content_path.read_text(encoding="utf-8")

        documents.append(DocumentSeed.model_validate(seed_data))

    return documents



def main() -> None:
    """Load and ingest the documents listed in the seed manifest."""
    parser = argparse.ArgumentParser(description="Ingest maintenance knowledge documents.")
    parser.add_argument(
        "--refresh",
        action="store_true",
        help="Replace existing chunks for documents in the seed manifest.",
    )
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parent.parent

    documents = load_seed_documents(
        project_root / "data" / "seed" / "documents.json",
        project_root / "data" / "documents",
    )

    with SessionLocal() as db:
        metadata_inserted, metadata_skipped = ingest_document_metadata(documents, db)
        chunks_inserted, documents_skipped = ingest_document_chunks(
            documents, db, refresh=args.refresh
        )

    print(f"Documents loaded: {len(documents)}")
    print(f"Metadata inserted: {metadata_inserted}")
    print(f"Metadata skipped: {metadata_skipped}")
    print(f"Chunks inserted: {chunks_inserted}")
    print(f"Documents skipped during chunking: {documents_skipped}")


if __name__ == "__main__":
    main()
