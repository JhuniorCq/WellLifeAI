
import asyncio

from app.core.mcp_client import get_mcp_tools


async def main():
    tools = await get_mcp_tools()

    get_goals_tool = next(
        (
            tool for tool in tools
            if tool.name == "get_wellness_goals"
        ),
        None
    )

    if get_goals_tool is None:
        raise RuntimeError(
            "No se encontró get_wellness_goals."
        )

    result = await get_goals_tool.ainvoke({})

    print("\nOBJETIVOS REGISTRADOS EN SQLITE")
    print("================================")
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
