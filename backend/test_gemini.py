
import asyncio
import time

from app.core.llm import llm


async def main():
    print("Probando conexión directa con Gemini...\n")

    start_time = time.perf_counter()

    try:
        result = await asyncio.wait_for(
            llm.ainvoke("Responde únicamente con la palabra: OK"),
            timeout=30
        )

        elapsed = time.perf_counter() - start_time

        print("Respuesta de Gemini:")

        content = result.content

        if isinstance(content, list):
            content = "\n".join(
                block["text"]
                for block in content
                if isinstance(block, dict) and block.get("type") == "text"
            )

        print(content)
        print(f"\nTiempo de respuesta: {elapsed:.2f} segundos")

    except asyncio.TimeoutError:
        print("ERROR: Gemini superó el límite de 30 segundos.")

    except Exception as error:
        print(f"ERROR: {type(error).__name__}: {error}")

        elapsed = time.perf_counter() - start_time
        print(f"Tiempo transcurrido: {elapsed:.2f} segundos")


if __name__ == "__main__":
    asyncio.run(main())
