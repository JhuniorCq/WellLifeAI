import sys
import os
from pathlib import Path

from langchain_mcp_adapters.client import MultiServerMCPClient

# Obtener la raíz del proyecto.
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Ruta absoluta del servidor MCP.
MCP_SERVER_PATH = PROJECT_ROOT / "mcp-server" / "server.py"


# Configurar el cliente MCP.
mcp_client = MultiServerMCPClient(
    {
        "welllife": {
            "command": sys.executable,
            "args": [str(MCP_SERVER_PATH)],
            "transport": "stdio"
        }
    }
)


async def get_mcp_tools():
    """
    Obtiene las herramientas disponibles en el servidor MCP
    y las convierte en herramientas compatibles con LangChain.
    """
    # The MCP SDK inherits only a safe subset of environment variables by
    # default. Forward DATABASE_URL explicitly so the child uses the same DB
    # as the backend (and the isolated DB selected by tests).
    database_url = os.getenv("DATABASE_URL")
    connection = mcp_client.connections["welllife"]
    if database_url:
        connection["env"] = {"DATABASE_URL": database_url}
    else:
        connection.pop("env", None)

    tools = await mcp_client.get_tools()
    return tools
