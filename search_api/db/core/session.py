from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
)


LocalAsyncSession = async_sessionmaker[AsyncSession]()
