import asyncio
from sqlalchemy import text
from app.db.session import engine

async def show_version():
    async with engine.connect() as conn:
        try:
            res = await conn.execute(text("SELECT version_num FROM alembic_version"))
            rows = res.fetchall()
            print("alembic_version rows:", rows)
        except Exception as e:
            print("error reading alembic_version:", repr(e))

asyncio.run(show_version())
def upgrade():
    op.create_index("ix_posts_author_id", "posts", ["author_id"])

def downgrade():
    op.drop_index("ix_posts_author_id", table_name="posts")
