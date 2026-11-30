
import asyncio

from app.core.mcp_client import get_mcp_tools


async def main():
    tools = await get_mcp_tools()

    save_tool = next(
        (tool for tool in tools if tool.name == "save_wellness_goal"),
        None
    )

    if save_tool is None:
        raise RuntimeError("No se encontró save_wellness_goal.")

    result = await save_tool.ainvoke({
        "title": "Objetivo de prueba de hidratación",
        "description": "Registrar de manera flexible los hábitos de hidratación.",
        "category": "hydration",
        "frequency": "Flexible"
    })

    print("\nRESULTADO DEL GUARDADO")
    print("======================")
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
