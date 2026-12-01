"""Fixtures compartidas de la suite de aceptación WellLifeAI."""

import importlib
import shutil
import tempfile
from pathlib import Path

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


def pytest_addoption(parser):
    parser.addoption(
        "--run-gemini",
        action="store_true",
        default=False,
        help="Ejecuta también los casos que llaman al modelo Gemini real.",
    )


def pytest_collection_modifyitems(config, items):
    if config.getoption("--run-gemini"):
        return
    skip_gemini = pytest.mark.skip(reason="Usa --run-gemini para habilitar llamadas reales a Gemini")
    for item in items:
        if "gemini" in item.keywords:
            item.add_marker(skip_gemini)


@pytest.fixture
def tmp_path():
    """Use a fresh workspace temp folder instead of the restricted OS temp."""
    test_dir = Path(__file__).resolve().parent
    path = Path(tempfile.mkdtemp(prefix=".pytest-run-", dir=test_dir))
    try:
        yield path
    finally:
        shutil.rmtree(path)


@pytest.fixture
def isolated_db(tmp_path, monkeypatch):
    """Base temporal compartida por el backend y el proceso MCP hijo."""
    database_url = f"sqlite:///{(tmp_path / 'welllife-tests.sqlite').as_posix()}"
    monkeypatch.setenv("DATABASE_URL", database_url)

    from app.database.base import Base
    from app.database import connection
    import app.database.models  # Registra todos los modelos en Base.metadata.

    engine = create_engine(
        database_url,
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(engine)
    test_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    monkeypatch.setattr(connection, "engine", engine)
    monkeypatch.setattr(connection, "SessionLocal", test_session)

    # El servidor MCP corre en un proceso aparte y lee DATABASE_URL del entorno.
    import server as mcp_server
    importlib.reload(mcp_server)
    monkeypatch.setattr(mcp_server, "SessionLocal", test_session)

    yield test_session

    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def graph(isolated_db):
    from langgraph.checkpoint.memory import InMemorySaver

    from app.graph.graph import build_welllife_graph

    return build_welllife_graph(InMemorySaver())
