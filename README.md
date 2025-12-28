# Document-Aware-Question-Answering-Service
This Python-based API ingests documents, processes them into a searchable internal format, and stores them for querying. When a user submits a query, the system retrieves the most relevant document sections and uses them as context to generate an answer strictly based on the ingested data, ensuring accurate and grounded responses.

This project implements a Document-Aware Question Answering Service using FastAPI, JWT authentication, MySQL database, and Retrieval-Augmented Generation (RAG).

Workflow:
1. Register and Login or Authorize to obtain JWT token.
2. Upload PDF/TXT document.
3. Each paragraph is stored as a separate record.
4. Embeddings are generated and saved.
5. Ask a question.
6. System retrieves the top-1 relevant paragraph.

Tech Stack:
FastAPI, MySQL, SQLAlchemy, JWT, Sentence Transformers.

Output:
Returns only the most relevant paragraph.

________________________________________
 Architecture Overview

 

________________________________________
How the System Works (Step by Step)

1.	User Registration & Login
•	User registers with username & password
•	Passwords are securely hashed
•	Login returns:
o	access_token
o	refresh_token

These tokens are required for all protected APIs.
________________________________________
2.	Document Upload (PDF / TXT)

What happens internally:
1.	User uploads a document
2.	Text is extracted using pdfplumber (for PDFs)
3.	Text is split paragraph-wise
4.	Each paragraph is:
o	Stored as a separate DB record
o	Converted into an embedding
5.	Embeddings + metadata are saved in MySQL

Result:
One paragraph = one searchable record
________________________________________

3.	Question Answering (RAG Flow)

When a user asks a question:
1.	Question is converted into an embedding
2.	All stored paragraph embeddings are fetched
3.	Cosine similarity is calculated
4.	Paragraphs are ranked
5.	Top-1 most relevant paragraph is returned
No full document dumping — only relevant content.
________________________________________

Database Design (Simplified)
documents table
Column	Description
id	Primary key
user_id	Owner of the document
content	Paragraph text
embedding	JSON vector
page_no	Page number (PDF)
________________________________________
Tech Stack
•	Backend: FastAPI
•	Auth: JWT (OAuth2)
•	Database: MySQL
•	ORM: SQLAlchemy
•	Embeddings: Sentence Transformers (all-MiniLM-L6-v2)
•	PDF Parsing: pdfplumber
•	Language: Python 3.11+
________________________________________

Installation & Setup

•	Clone the Repository
	git clone : https://github.com/Rajinamo/Document-Aware-Question-Answering-Service.git

•	Create Virtual Environment
	python -m venv venv
	venv\Scripts\activate   # Windows
•	Install Dependencies
	pip install -r requirements.txt
•	Configure Database
Update database.py with your MySQL credentials.

Example:

DATABASE_URL = "mysql+pymysql://user:password@localhost/db_name"
Ensure required tables exist.

Database setup:
DB creation: 

Run the below query to create database:

CREATE DATABASE docqa;

Run the below query to create table “Users”:

CREATE TABLE users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(100) UNIQUE,
  hashed_password VARCHAR(255)
);

Run the below query to create table “Documents”:

CREATE TABLE documents (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT,
  content TEXT,
  embedding JSON,
   page_no INT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
________________________________________
Run the Server

uvicorn app.main:app --reload
Open:
http://127.0.0.1:8000/docs
________________________________________
How to Use the API (Swagger)
1.	Authorize
•	Open the Swagger UI page - http://127.0.0.1:8000/docs
•	Click the Authorize icon at the top-right corner.
•	In the authorization popup:
•	Enter your Username
•	Enter your Password
•	Click Authorize.
•	Once authorized successfully, close the popup.
 



2.	Upload Document

POST /documents/upload
•	Upload PDF or TXT file
•	Response:
{
  "message": "Document uploaded and indexed successfully",
  "details": {
    "chunks_created": 10
  }
}
________________________________________
3.	Ask a Question

POST /query
Request:
{
  "question": "Which country is known for engineering excellence?"
}
Response:
{
  "question": "Which country is known for engineering excellence?",
  "answer": "Paragraph 2: Germany is a European country known for its strong economy and engineering excellence.",
  "context_used": [
    {
      "score": 0.89,
      "content": "Paragraph 2: Germany is a European country known for its strong economy and engineering excellence."
    }
  ]
}
________________________________________
Output Behavior (Expected)
•	Only relevant paragraph
•	No full document returned
•	High accuracy due to semantic matching
•	Supports large documents efficiently

Security Notes

•	Passwords are hashed (bcrypt)
•	JWT tokens protect all sensitive endpoints
•	Each user accesses only their own documents


