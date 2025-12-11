import asyncio
from sqlalchemy import text
from app.db.session import engine

async def show_tables():
    async with engine.begin() as conn:
        res = await conn.run_sync(lambda sync_conn: sync_conn.execute(text(
            "SELECT tablename FROM pg_catalog.pg_tables WHERE schemaname='public'")))
        rows = res.fetchall()
        print("tables:", [r[0] for r in rows])

asyncio.run(show_tables())
