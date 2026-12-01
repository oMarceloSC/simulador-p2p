import matplotlib.pyplot as plt
import networkx as nx

from matplotlib.patches import Patch
from src.network import P2PNetwork


def visualize_network(
    network: P2PNetwork,
    topology: str = "",
    result: dict | None = None
):
    graph = network.graph

    if topology in ("ring", "mesh"):
        positions = nx.circular_layout(graph)
    else:
        positions = nx.spring_layout(graph, seed=42)

    source_node = None
    found_node = None
    path = []

    if result is not None:
        source_node = result["source_node"]
        found_node = result["found_node"]
        path = result["path"]

    node_colors = []

    for node_id in graph.nodes:
        if node_id == source_node == found_node:
            node_colors.append("#f59e0b")

        elif node_id == source_node:
            node_colors.append("#7c3aed")

        elif node_id == found_node:
            node_colors.append("#16a34a")

        elif node_id in path:
            node_colors.append("#2563eb")

        else:
            node_colors.append("#94a3b8")

    labels = {
        node_id: (
            f"{node_id}\n"
            f"{', '.join(network.get_resources(node_id))}"
        )
        for node_id in graph.nodes
    }

    plt.figure(figsize=(10, 8))

    nx.draw_networkx_nodes(
        graph,
        positions,
        node_color=node_colors,
        node_size=1100
    )

    nx.draw_networkx_edges(
        graph,
        positions,
        edge_color="#94a3b8",
        width=1.5,
        alpha=0.6
    )

    nx.draw_networkx_labels(
        graph,
        positions,
        labels=labels,
        font_size=9,
        font_color="white"
    )

    if len(path) > 1:
        path_edges = list(zip(path, path[1:]))

        nx.draw_networkx_edges(
            graph,
            positions,
            edgelist=path_edges,
            edge_color="#16a34a",
            width=3
        )

    title = f"Rede P2P - {topology.upper()}"

    if result is not None:
        status = (
            "Encontrado"
            if result["found"]
            else "Não encontrado"
        )

        title += (
            f"\nAlgoritmo: {result['algorithm']}"
            f" | Recurso: {result['resource_id']}"
            f" | {status}"
            f"\nMensagens: {result['total_messages']}"
            f" | Nós envolvidos: {result['nodes_involved']}"
        )

        legend = [
            Patch(color="#94a3b8", label="Nó comum"),
            Patch(color="#2563eb", label="Caminho"),
            Patch(color="#7c3aed", label="Origem"),
            Patch(color="#16a34a", label="Destino"),
            Patch(color="#f59e0b", label="Recurso local")
        ]

        plt.gca().set_aspect("equal")

        plt.legend(
            handles=legend,
            loc="lower center",
            bbox_to_anchor=(0.5, -0.05),
            ncol=3
        )

    plt.title(title)
    plt.axis("off")
    plt.tight_layout()
    plt.show()