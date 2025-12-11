import asyncio
from sqlalchemy import text
from app.db.session import engine

async def smoke():
    async with engine.begin() as conn:
        await conn.execute(text("INSERT INTO authors (name, email) VALUES ('Test Author','test@example.com')"))
        res = await conn.run_sync(lambda sync_conn: sync_conn.execute(text("SELECT id, name, email FROM authors WHERE email='test@example.com'")))
        print("inserted:", res.fetchall())
        await conn.execute(text("DELETE FROM authors WHERE email='test@example.com'"))

asyncio.run(smoke())
