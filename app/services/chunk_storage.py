from sqlalchemy.orm import Session

from app.models.document_chunk import DocumentChunk


def save_document_chunks(
    db: Session,
    document_id: int,
    chunks: list
):

    for chunk in chunks:

        new_chunk = DocumentChunk(
            document_id=document_id,
            chunk_index=chunk["chunk_index"],
            chunk_text=chunk["chunk_text"],
            start_word=chunk["start_word"],
            end_word=chunk["end_word"]
        )

        db.add(new_chunk)

    db.commit()