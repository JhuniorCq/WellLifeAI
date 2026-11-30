
import asyncio
import time

from google import genai

from app.core.config import settings


async def main():
    print("Probando Gemini mediante el SDK oficial de Google...\n")
    print(f"Modelo: {settings.GEMINI_MODEL}")

    client = genai.Client(
        api_key=settings.GEMINI_API_KEY
    )

    start_time = time.perf_counter()

    try:
        response = await asyncio.wait_for(
            client.aio.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents="Responde únicamente con la palabra OK."
            ),
            timeout=30
        )

        elapsed = time.perf_counter() - start_time

        print("\nRespuesta:")
        print(response.text)
        print(f"\nTiempo de respuesta: {elapsed:.2f} segundos")

    except asyncio.TimeoutError:
        print("\nERROR: La solicitud superó los 30 segundos.")

    except Exception as error:
        print(f"\nERROR: {type(error).__name__}: {error}")

    finally:
        await client.aio.aclose()


if __name__ == "__main__":
    asyncio.run(main())
