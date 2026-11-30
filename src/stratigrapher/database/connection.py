"""Database engine, session, and schema initialization helpers."""

from pathlib import Path

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from stratigrapher.database.base import Base


def create_db_engine(db_path: Path | str) -> Engine:
    """Create a SQLite engine for the database at ``db_path``."""
    return create_engine(f"sqlite:///{db_path}", echo=False)


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Create a session factory bound to ``engine``."""
    return sessionmaker(bind=engine, expire_on_commit=False)


def init_db(engine: Engine) -> None:
    """Create all tables registered with the declarative base."""
    Base.metadata.create_all(engine)
