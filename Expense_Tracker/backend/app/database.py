# backend/app/database.py
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from .config import settings

# ----------------------------------------------------------------------
# Async engine – uses the `aiomysql` driver so FastAPI stays fully async.
# ----------------------------------------------------------------------
engine: AsyncEngine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,               # set True if you want to see raw SQL in console
    future=True,
    pool_pre_ping=True,
)

# ----------------------------------------------------------------------
# Session factory – each request gets its own AsyncSession.
# ----------------------------------------------------------------------
AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)


# ----------------------------------------------------------------------
# FastAPI dependency that yields a DB session and closes it after the request.
# ----------------------------------------------------------------------
async def get_db() -> AsyncSession:
    """
    Usage in a path operation:

        async def my_endpoint(..., db: AsyncSession = Depends(get_db)):
            ...

    The `async with` block guarantees the session is closed even if an
    exception occurs.
    """
    async with AsyncSessionLocal() as session:
        yield session
