import json
import re
from sentence_transformers import SentenceTransformer
from sqlalchemy.orm import Session
from app.models import Document

model = SentenceTransformer("all-MiniLM-L6-v2")


def ingest_document(text: str, user_id: int, db: Session, page_no: int | None = None):
    """
    Splits document into logical paragraphs and stores each as one DB record
    """

    # ✅ Normalize spaces
    text = re.sub(r"\s+", " ", text).strip()

    # ✅ Split by "Paragraph X:"
    parts = re.split(r"(Paragraph\s+\d+:)", text)

    paragraphs = []
    for i in range(1, len(parts), 2):
        paragraph = (parts[i] + parts[i + 1]).strip()
        paragraphs.append(paragraph)

    saved = 0

    for para in paragraphs:
        embedding = model.encode(para).tolist()

        doc = Document(
            user_id=user_id,
            content=para,
            embedding=json.dumps(embedding),
            page_no=page_no
        )

        db.add(doc)
        saved += 1

    db.commit()

    return {
        "chunks_created": saved
    }
