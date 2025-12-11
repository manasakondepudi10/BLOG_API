# app/main.py
from typing import List, Optional
import datetime

from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from app.db.session import get_db
from app.models import Author, Post
# top of app/main.py (after other imports)
from app.schemas import AuthorCreate, AuthorRead, PostCreate, PostRead


# ---------------------------------------------------------------------
# Create FastAPI app (MUST be defined before any @app.* decorators)
# ---------------------------------------------------------------------
app = FastAPI(title="Blog API - Authors & Posts (async)")


# ---------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------

@app.get("/posts", response_model=List[PostRead])
async def list_posts(author_id: Optional[int] = None, db: AsyncSession = Depends(get_db)):
    """
    List posts. If author_id provided, filter posts by that author.
    Uses selectinload to eager-load author (prevents N+1).
    """
    q = select(Post).options(selectinload(Post.author))
    if author_id is not None:
        q = q.where(Post.author_id == author_id)
    res = await db.execute(q)
    posts = res.scalars().all()
    return posts


# Authors endpoints
@app.post("/authors", response_model=AuthorRead, status_code=status.HTTP_201_CREATED)
async def create_author(payload: AuthorCreate, db: AsyncSession = Depends(get_db)):
    q = select(Author).where(Author.email == payload.email)
    result = await db.execute(q)
    existing = result.scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    author = Author(name=payload.name, email=payload.email)
    db.add(author)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=400, detail="Integrity error creating author")
    await db.refresh(author)
    return author


@app.get("/authors", response_model=List[AuthorRead])
async def list_authors(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    q = select(Author).offset(skip).limit(limit)
    result = await db.execute(q)
    authors = result.scalars().all()
    return authors


@app.get("/authors/{author_id}", response_model=AuthorRead)
async def get_author(author_id: int, db: AsyncSession = Depends(get_db)):
    q = select(Author).where(Author.id == author_id)
    result = await db.execute(q)
    author = result.scalar_one_or_none()
    if not author:
        raise HTTPException(status_code=404, detail="Author not found")
    return author


@app.put("/authors/{author_id}", response_model=AuthorRead)
async def update_author(author_id: int, payload: AuthorCreate, db: AsyncSession = Depends(get_db)):
    q = select(Author).where(Author.id == author_id)
    result = await db.execute(q)
    author = result.scalar_one_or_none()
    if not author:
        raise HTTPException(status_code=404, detail="Author not found")
    author.name = payload.name
    author.email = payload.email
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=400, detail="Integrity error updating author")
    await db.refresh(author)
    return author


@app.delete("/authors/{author_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_author(author_id: int, db: AsyncSession = Depends(get_db)):
    q = select(Author).where(Author.id == author_id)
    result = await db.execute(q)
    author = result.scalar_one_or_none()
    if not author:
        raise HTTPException(status_code=404, detail="Author not found")
    await db.delete(author)
    await db.commit()
    return None


# Posts endpoints
@app.post("/posts", response_model=PostRead, status_code=status.HTTP_201_CREATED)
async def create_post(payload: PostCreate, db: AsyncSession = Depends(get_db)):
    # ensure author exists
    q = select(Author).where(Author.id == payload.author_id)
    res = await db.execute(q)
    author = res.scalar_one_or_none()
    if not author:
        raise HTTPException(status_code=400, detail="Author not found")

    post = Post(title=payload.title, body=payload.body, author_id=payload.author_id)
    db.add(post)
    try:
        await db.commit()
        await db.refresh(post)
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=400, detail="Integrity error creating post")
    except Exception:
        await db.rollback()
        raise HTTPException(status_code=500, detail="Unexpected server error")

    # fetch post with author loaded for response
    q2 = select(Post).options(selectinload(Post.author)).where(Post.id == post.id)
    res2 = await db.execute(q2)
    post_with_author = res2.scalar_one()
    return post_with_author


@app.get("/posts/{post_id}", response_model=PostRead)
async def get_post(post_id: int, db: AsyncSession = Depends(get_db)):
    q = select(Post).where(Post.id == post_id).options(selectinload(Post.author))
    result = await db.execute(q)
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post


@app.put("/posts/{post_id}", response_model=PostRead)
async def update_post(post_id: int, payload: PostCreate, db: AsyncSession = Depends(get_db)):
    q = select(Post).where(Post.id == post_id)
    result = await db.execute(q)
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    if payload.author_id != post.author_id:
        r = await db.execute(select(Author).where(Author.id == payload.author_id))
        if not r.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="author_id does not exist")
        post.author_id = payload.author_id
    post.title = payload.title
    post.body = payload.body
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=400, detail="Error updating post")
    await db.refresh(post)
    # reload author
    q2 = select(Post).options(selectinload(Post.author)).where(Post.id == post.id)
    r2 = await db.execute(q2)
    return r2.scalar_one()


@app.delete("/posts/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(post_id: int, db: AsyncSession = Depends(get_db)):
    q = select(Post).where(Post.id == post_id)
    result = await db.execute(q)
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    await db.delete(post)
    await db.commit()
    return None


@app.get("/authors/{author_id}/posts", response_model=List[PostRead])
async def get_author_posts(author_id: int, skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Author).where(Author.id == author_id))
    if not res.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Author not found")
    q = select(Post).where(Post.author_id == author_id).options(selectinload(Post.author)).offset(skip).limit(limit)
    result = await db.execute(q)
    posts = result.scalars().all()
    return posts


@app.get("/")
async def root():
    return {"ok": True, "message": "Blog API running"}
