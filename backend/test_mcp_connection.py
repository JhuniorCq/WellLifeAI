import asyncio
from app.core.mcp_client import get_mcp_tools

async def main():
    print("Conectando con el servidor MCP...")

    tools = await get_mcp_tools()

    print("\nHerramientas disponibles:")

    for tool in tools:
        print(f"- {tool.name}: {tool.description}")

    print(f"\nTotal de herramientas: {len(tools)}")


if __name__ == "__main__":
    asyncio.run(main())