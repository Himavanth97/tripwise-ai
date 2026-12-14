from typing import Generator
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session

from app.config import get_settings

settings = get_settings()


def _build_engine():
    db_url = settings.effective_database_url
    connect_args = {}

    if db_url.startswith("sqlite"):
        connect_args = {"check_same_thread": False}
    elif db_url.startswith("mysql+pymysql"):
        # Handle Aiven/Railway SSL query flags gracefully for PyMySQL
        parsed = urlparse(db_url)
        query = parse_qs(parsed.query)
        ssl_mode = query.pop("ssl-mode", query.pop("ssl_mode", [None]))[0]
        if ssl_mode and ssl_mode.upper() in {"REQUIRED", "VERIFY_CA", "VERIFY_IDENTITY"}:
            connect_args["ssl"] = {"ssl": {}}
        new_query = urlencode({k: v[0] for k, v in query.items()})
        db_url = urlunparse(parsed._replace(query=new_query))

    return create_engine(
        db_url,
        connect_args=connect_args,
        pool_pre_ping=True,
        future=True,
    )


engine = _build_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create tables if they do not exist (auto-migration for SQLite & Cloud MySQL)."""
    from app import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
