"""
数据库连接与管理
SQLite + SQLAlchemy (async) — 零配置，竞赛友好
"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from config import DATABASE_URL

engine = create_async_engine(DATABASE_URL, echo=False)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def init_db():
    """创建所有表 — 应用启动时自动调用"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_db():
    """FastAPI 依赖注入 — 每个请求拿一个会话"""
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()
