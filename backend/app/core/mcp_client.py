import sys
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
    tools = await mcp_client.get_tools()
    return tools