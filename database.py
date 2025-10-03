from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy import Column, String, Integer, ForeignKey
from contextlib import asynccontextmanager
import os

Base = declarative_base()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./flight_manager.db")

engine = create_async_engine(DATABASE_URL, echo=True)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class AirplaneDB(Base):
    __tablename__ = "airplanes"

    id = Column(String(36), primary_key=True, index=True)
    model = Column(String(100), nullable=False)
    capacity = Column(Integer, nullable=False)
    registration = Column(String(20), unique=True, nullable=False)


class FlightDB(Base):
    __tablename__ = "flights"

    id = Column(String(36), primary_key=True, index=True)
    airplane_id = Column(String(36), ForeignKey("airplanes.id"), nullable=False)
    origin = Column(String(3), nullable=False)
    destination = Column(String(3), nullable=False)
    departure_time = Column(String(25), nullable=False)  # ISO format
    arrival_time = Column(String(25), nullable=False)  # ISO format
    status = Column(String(20), nullable=False, default="scheduled")


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@asynccontextmanager
async def get_db_session():
    """Контекстный менеджер для сессии БД"""
    session = AsyncSessionLocal()
    try:
        yield session
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()
