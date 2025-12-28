import pdfplumber
from fastapi import FastAPI, Depends, UploadFile, File, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import engine, get_db
from app import models, schemas
from app.auth.jwt import (
    create_access_token,
    create_refresh_token,
    get_current_user,
    refresh_access_token
)
from app.auth.auth import verify_password, get_password_hash
from app.rag.ingest import ingest_document
from app.rag.search import answer_question


# -------------------------------------------------
# App setup
# -------------------------------------------------
app = FastAPI(title="FastAPI + JWT + RAG")


@app.on_event("startup")
def on_startup():
    """
    Create database tables on application startup
    """
    models.Base.metadata.create_all(bind=engine)


# -------------------------------------------------
# AUTH APIs
# -------------------------------------------------
@app.post("/register")
def register(
    user: schemas.UserCreate,
    db: Session = Depends(get_db)
):
    existing = db.query(models.User).filter_by(username=user.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="User already exists")

    new_user = models.User(
        username=user.username,
        hashed_password=get_password_hash(user.password)
    )

    db.add(new_user)
    db.commit()

    return {"message": "User registered successfully"}


# -------------------------------------------------
# Login APIs
# -------------------------------------------------

@app.post("/login")
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    user = db.query(models.User).filter_by(username=form.username).first()

    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials"
        )

    return {
        "access_token": create_access_token({"sub": user.username}),
        "refresh_token": create_refresh_token({"sub": user.username}),
        "token_type": "bearer"
    }

# -------------------------------------------------
# DOCUMENT UPLOAD (RAG INGESTION)
# -------------------------------------------------
@app.post("/documents/upload")
def upload_document(
    file: UploadFile = File(...),
    user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not file.filename.lower().endswith((".pdf", ".txt")):
        raise HTTPException(status_code=400, detail="Only PDF or TXT supported")

    records_saved = 0

    # ---------- PDF handling ----------
    if file.filename.lower().endswith(".pdf"):
        with pdfplumber.open(file.file) as pdf:
            for page_no, page in enumerate(pdf.pages, start=1):
                page_text = page.extract_text()

                if not page_text:
                    continue

                # ✅ Split page into PARAGRAPHS
                paragraphs = [
                    p.strip()
                    for p in page_text.split("\n\n")
                    if p.strip()
                ]

                for paragraph in paragraphs:
                    ingest_document(
                        text=paragraph,
                        user_id=user.id,
                        page_no=page_no,
                        db=db
                    )
                    records_saved += 1

    # ---------- TXT handling ----------
    else:
        raw_text = file.file.read().decode("utf-8")

        paragraphs = [
            p.strip()
            for p in raw_text.split("\n\n")
            if p.strip()
        ]

        for paragraph in paragraphs:
            ingest_document(
                text=paragraph,
                user_id=user.id,
                page_no=1,
                db=db
            )
            records_saved += 1

    if records_saved == 0:
        raise HTTPException(status_code=400, detail="No valid content found")

    return {
        "message": "Document uploaded and indexed successfully",
        "paragraphs_saved": records_saved
    }


# -------------------------------------------------
# RAG QUESTION ANSWERING
# -------------------------------------------------
@app.post("/query")
def query(
    req: schemas.QuestionRequest,
    user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return answer_question(
        question=req.question,
        user_id=user.id,
        db=db
    )
