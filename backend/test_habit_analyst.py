
import asyncio
import time

from langchain_core.callbacks import BaseCallbackHandler

from app.agents.habit_analyst import build_habit_analyst


class ExecutionLogger(BaseCallbackHandler):

    def __init__(self):
        self.start_time = time.perf_counter()

    def log(self, message):
        elapsed = time.perf_counter() - self.start_time
        print(f"[{elapsed:.2f}s] {message}", flush=True)

    def on_chat_model_start(self, serialized, messages, **kwargs):
        self.log("Gemini: comienza una solicitud.")

    def on_llm_start(self, serialized, prompts, **kwargs):
        self.log("LLM: comienza una solicitud.")

    def on_llm_end(self, response, **kwargs):
        self.log("Gemini: finaliza una solicitud.")

    def on_llm_error(self, error, **kwargs):
        self.log(f"Gemini: error: {error}")

    def on_tool_start(self, serialized, input_str, **kwargs):
        tool_name = serialized.get("name", "herramienta desconocida")
        self.log(f"MCP: comienza herramienta {tool_name}.")

    def on_tool_end(self, output, **kwargs):
        self.log("MCP: finaliza herramienta.")

    def on_tool_error(self, error, **kwargs):
        self.log(f"MCP: error: {error}")


async def main():
    print("Construyendo el agente Analista de Hábitos...")

    start_time = time.perf_counter()

    analyst = await build_habit_analyst()

    build_time = time.perf_counter() - start_time

    print(f"Agente construido en {build_time:.2f} segundos.\n")

    question = "¿Cómo han sido mis hábitos durante los últimos 7 días?"

    logger = ExecutionLogger()

    print(f"Usuario: {question}\n")
    print("Iniciando análisis...\n")

    try:
        result = await asyncio.wait_for(
            analyst.ainvoke(
                {"messages": [{"role": "user", "content": question}]},
                config={"callbacks": [logger]}
            ),
            timeout=120
        )

        response = result["messages"][-1].content

        if isinstance(response, list):
            response = "\n".join(
                block["text"]
                for block in response
                if isinstance(block, dict) and block.get("type") == "text"
            )

        print("\nAnalista de Hábitos:")
        print(response)

    except asyncio.TimeoutError:
        print("\nLa ejecución superó el límite de 120 segundos.")
        print("Se detuvo la espera para evitar otra ejecución prolongada.")

    except Exception as error:
        print(f"\nError durante la ejecución: {type(error).__name__}: {error}")

    print(f"\nTiempo total de análisis: {time.perf_counter() - logger.start_time:.2f} segundos")


if __name__ == "__main__":
    asyncio.run(main())
