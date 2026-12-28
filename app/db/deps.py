from contextlib import contextmanager
from typing import Generator

from db.session import SingletonDB
from sqlalchemy import NullPool
from sqlalchemy.orm import scoped_session

# Useful for serverless ms
SingletonDB.default_engine_params = {"poolclass": NullPool, "connect_args": {"connect_timeout": 10}}


def get_session() -> Generator:
    sess = None
    try:
        sess = scoped_session(SingletonDB.get_db())
        yield sess
    finally:
        if sess:
            sess.close()


def get_ro_session() -> Generator:
    sess = None
    try:
        sess = scoped_session(SingletonDB.get_ro_db())
        # This is actually what makes this session RO.
        sess.flush = lambda: None  # type: ignore
        yield sess
    finally:
        if sess:
            sess.close()


@contextmanager
def get_ro_ws_session() -> Generator:
    session = None
    session_factory = SingletonDB.get_ro_db()
    session = session_factory()
    try:
        session.flush = lambda: None
        yield session

    finally:
        if session:
            session.close()
