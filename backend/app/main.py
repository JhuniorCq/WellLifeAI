
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

from app.api.routes import health, ai, database, habits
from app.database.init_db import init_db
from app.graph.graph import build_welllife_graph


@asynccontextmanager
async def lifespan(app: FastAPI):

    # Inicializar la base de datos de la aplicación
    init_db()

    # Ruta de la base de datos del checkpointer
    checkpoint_db = (
        Path(__file__).resolve().parent.parent
        / "data"
        / "checkpoints.sqlite"
    )

    checkpoint_db.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Mantener abierto el checkpointer durante la ejecución
    async with AsyncSqliteSaver.from_conn_string(
        str(checkpoint_db)
    ) as checkpointer:

        # Construir el grafo
        graph = build_welllife_graph(checkpointer)

        # Compartir el grafo con los endpoints
        app.state.graph = graph

        yield


app = FastAPI(
    title="WellLife AI",
    description="Asistente multiagente para hábitos saludables",
    version="1.0.0",
    lifespan=lifespan
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "https://well-life-ai.vercel.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


app.include_router(health.router)
app.include_router(ai.router)
app.include_router(database.router)
app.include_router(habits.router)


@app.get("/")
async def root():
    return {
        "message": "Bienvenido a WellLife AI"
    }
