from passlib.context import CryptContext
from .database import async_session
from .models import users
import sqlalchemy

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


async def create_user(username: str, password: str):
    async with async_session() as session:
        stmt = sqlalchemy.select(users).where(users.c.username == username)
        result = await session.execute(stmt)
        row = result.fetchone()
        if not row:
            pw_hash = pwd_context.hash(password)
            await session.execute(
                users.insert().values(username=username, password_hash=pw_hash)
            )
            await session.commit()


async def get_user_by_username(username: str):
    async with async_session() as session:
        stmt = sqlalchemy.select(users).where(users.c.username == username)
        result = await session.execute(stmt)
        row = result.fetchone()
        if not row:
            return None
        return dict(row._mapping)


async def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)
