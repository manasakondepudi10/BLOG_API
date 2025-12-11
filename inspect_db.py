import asyncio
from sqlalchemy import text
from app.db.session import engine

async def inspect():
    async with engine.begin() as conn:
        authors = await conn.run_sync(
            lambda c: c.execute(text("SELECT * FROM authors"))
        )
        posts = await conn.run_sync(
            lambda c: c.execute(text("SELECT * FROM posts"))
        )
        print("AUTHORS:", authors.fetchall())
        print("POSTS:", posts.fetchall())

asyncio.run(inspect())
