
from app.graph.graph import build_welllife_graph


def main():
    print("Construyendo el grafo de WellLife AI...")

    graph = build_welllife_graph()

    print("Grafo construido y compilado correctamente.")

    # Obtener la representación del grafo.
    print("\nEstructura del grafo:")
    print(graph.get_graph().draw_ascii())


if __name__ == "__main__":
    main()
