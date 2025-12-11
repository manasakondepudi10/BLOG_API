📘 Blog API — Authors & Posts (Async FastAPI + SQLAlchemy + Alembic)

A simple, fully asynchronous Blog API built using FastAPI, SQLAlchemy 2.0 async ORM, and Alembic migrations.
This backend demonstrates one-to-many relationships, validation, and RESTful CRUD operations.

🚀 Features

Async FastAPI application

Full CRUD for Authors and Posts

SQLAlchemy ORM with async PostgreSQL session

Automatic database migrations using Alembic

Relationship loading using selectinload

Input/output validation using Pydantic v2

Clean project structure

📂 Project Structure
blog-api/
│
├── app/
│   ├── db/
│   │   ├── session.py
│   │   └── base.py
│   ├── models.py
│   ├── schemas.py
│   └── main.py
│
├── alembic/
│   ├── versions/
│   │   └── <generated migration files>
│   └── env.py
│
├── alembic.ini
├── requirements.txt
└── README.md

🛠️ 1. Setup Instructions
✅ Prerequisites

Make sure you have installed:

Tool	Version
Python	3.11+
PostgreSQL	12+
PowerShell or Terminal	—
(Optional) pgAdmin / Azure Data Studio	GUI client
⚙️ 2. Create Development Environment
1️⃣ Clone the repository
git clone <your-repo-url>
cd blog-api

2️⃣ Create & activate a virtual environment

PowerShell:

python -m venv .venv
.venv\Scripts\activate

3️⃣ Install dependencies
pip install -r requirements.txt

🗄️ 3. Configure the Database
1️⃣ Create a PostgreSQL database

Use pgAdmin / GUI / CLI:

CREATE DATABASE blog_api;

2️⃣ Update alembic.ini

Find:

sqlalchemy.url = postgresql+asyncpg://user:password@localhost:5432/blog_api


Replace with your DB credentials.

3️⃣ Run migrations
alembic upgrade head


You should see:

Running upgrade ... create authors and posts

▶️ 4. Run the Application
uvicorn app.main:app --reload


API running at:

👉 http://127.0.0.1:8000

👉 Swagger docs: http://127.0.0.1:8000/docs

👉 Redoc docs: http://127.0.0.1:8000/redoc

🧱 5. Database Schema

The project contains two tables:

📘 Authors Table
Column	Type	Notes
id	SERIAL PK	Unique author ID
name	VARCHAR	Required
email	VARCHAR	Unique, required
📝 Posts Table
Column	Type	Notes
id	SERIAL PK	Post ID
title	VARCHAR	Required
body	TEXT	Required
created_at	TIMESTAMP	Auto-generated
author_id	INT FK	References authors.id (CASCADE on delete)
🔗 Relationship (ERD)
┌──────────────┐      1     ┌───────────────┐
│   Authors    │────────────│     Posts      │
└──────────────┘            └───────────────┘
      │  id  ───────────▶  author_id


One Author → Many Posts

📡 6. API Documentation

Below is a complete reference for all endpoints, with request/response examples.

👤 Authors API
➕ Create Author

POST /authors

Request
{
  "name": "Alice",
  "email": "alice@example.com"
}

Response
{
  "id": 1,
  "name": "Alice",
  "email": "alice@example.com"
}

📄 List Authors

GET /authors

Response
[
  {"id":1,"name":"Alice","email":"alice@example.com"},
  {"id":2,"name":"Bob","email":"bob@example.com"}
]

🔍 Get Author

GET /authors/{author_id}

Response
{
  "id": 1,
  "name": "Alice",
  "email": "alice@example.com"
}

✏️ Update Author

PUT /authors/{author_id}

Request
{
  "name": "Alice Updated",
  "email": "alice_new@example.com"
}

❌ Delete Author

DELETE /authors/{author_id}

Returns: 204 No Content

📝 Posts API
➕ Create Post

POST /posts

Request
{
  "title": "My First Post",
  "body": "Hello world!",
  "author_id": 1
}

Response
{
  "id": 10,
  "title": "My First Post",
  "body": "Hello world!",
  "created_at": "2025-12-10T12:33:10.123Z",
  "author_id": 1,
  "author": {
    "id": 1,
    "name": "Alice",
    "email": "alice@example.com"
  }
}

📄 List Posts

GET /posts

Response
[
  {
    "id": 10,
    "title": "My First Post",
    "body": "Hello world",
    "created_at": "...",
    "author_id": 1,
    "author": {...}
  }
]

🔍 Get Post

GET /posts/{post_id}

✏️ Update Post

PUT /posts/{post_id}

❌ Delete Post

DELETE /posts/{post_id}

🧭 List posts for an author

GET /authors/{author_id}/posts

Response
[
  {
    "id": 18,
    "title": "Smoke test post",
    "body": "content",
    "created_at": "...",
    "author_id": 8,
    "author": { "id": 8, "name": "Bob", "email": "bob@example.com" }
  }
]

🧪 7. Smoke Testing (PowerShell)

Create request JSON:

@'
{"title":"Test","body":"Hello","author_id":3}
'@ | Out-File post.json -Encoding utf8


Send request:

curl.exe --% -X POST "http://127.0.0.1:8000/posts" -H "Content-Type: application/json" --data-binary "@post.json"
