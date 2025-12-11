from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import declarative_base
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str

    # Pydantic v2 / pydantic-settings config
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8-sig",  # handles any BOM safely
        extra="ignore",                 # ignore any stray keys like "﻿database_url"
        env_prefix="",                  # no prefix, use DATABASE_URL directly
    )


settings = Settings()

# create async engine and session factory
engine = create_async_engine(settings.database_url, echo=True, future=True)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

# Base for models
Base = declarative_base()


# FastAPI dependency
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
