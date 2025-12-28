import json
import numpy as np
from sqlalchemy.orm import Session
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from app.models import Document

model = SentenceTransformer("all-MiniLM-L6-v2")


def answer_question(
    question: str,
    user_id: int,
    db: Session
):
    # Encode question
    question_embedding = model.encode(question).reshape(1, -1)

    documents = db.query(Document).filter(
        Document.user_id == user_id
    ).all()

    if not documents:
        return {"answer": "No documents found"}

    best_score = -1
    best_match = None

    for doc in documents:
        embedding = np.array(json.loads(doc.embedding)).reshape(1, -1)
        score = cosine_similarity(question_embedding, embedding)[0][0]

        if score > best_score:
            best_score = score
            best_match = doc

    return {
        "question": question,
        "answer": best_match.content,
        "page_no": best_match.page_no,
        "similarity_score": round(best_score, 4)
    }
