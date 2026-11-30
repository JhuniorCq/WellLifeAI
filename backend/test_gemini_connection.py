
import asyncio
from app.core.llm import llm


async def main():
    try:
        response = await llm.ainvoke(
            "Responde únicamente: conexión correcta."
        )

        print("\nRESPUESTA DEL MODELO")
        print("====================")
        print(response.content)

    except Exception as error:
        print("\nERROR DE CONEXIÓN")
        print("=================")
        print(error)


if __name__ == "__main__":
    asyncio.run(main())
