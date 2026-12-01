import csv
import random

from pathlib import Path
from itertools import combinations
from collections import defaultdict
from statistics import mean

import matplotlib.pyplot as plt

from src.network import P2PNetwork
from src.validator import NetworkValidator
from src.algorithms.flooding import flooding
from src.algorithms.random_walk import random_walk

# CONFIGURAÇÕES DO BENCHMARK

BASE_DIR = Path(__file__).resolve().parent.parent

RESULTS_DIR = BASE_DIR / "results"
CHARTS_DIR = RESULTS_DIR / "charts"

NETWORK_SIZES = [12, 50, 100]
TTL_VALUES = [2, 5, 10]

TOPOLOGIES = [
    "ring",
    "star",
    "mesh",
    "random"
]

ALGORITHMS = {
    "flooding": flooding,
    "random_walk": random_walk
}

REPETITIONS = 30
RANDOM_SEED = 42

TOPOLOGY_NAMES = {
    "ring": "Anel",
    "star": "Estrela",
    "mesh": "Malha completa",
    "random": "Aleatória"
}

# GERAÇÃO DAS REDES

def generate_network(topology, num_nodes, rng):
    nodes = [
        f"n{i}"
        for i in range(1, num_nodes + 1)
    ]

    resources = {
        node: [f"r{i}"]
        for i, node in enumerate(nodes, start=1)
    }

    edges = []

    if topology == "ring":
        for i in range(num_nodes):
            edges.append([
                nodes[i],
                nodes[(i + 1) % num_nodes]
            ])

        min_neighbors = 2
        max_neighbors = 2

    elif topology == "star":
        for node in nodes[1:]:
            edges.append([
                nodes[0],
                node
            ])

        min_neighbors = 1
        max_neighbors = num_nodes - 1

    elif topology == "mesh":
        edges = [
            list(edge)
            for edge in combinations(nodes, 2)
        ]

        min_neighbors = num_nodes - 1
        max_neighbors = num_nodes - 1

    elif topology == "random":
        existing_edges = set()

        for i in range(num_nodes):
            source = nodes[i]
            target = nodes[(i + 1) % num_nodes]

            edge = tuple(sorted([source, target]))

            existing_edges.add(edge)
            edges.append(list(edge))

        extra_edges = num_nodes // 2

        while extra_edges > 0:
            source, target = rng.sample(nodes, 2)

            edge = tuple(sorted([source, target]))

            if edge in existing_edges:
                continue

            existing_edges.add(edge)
            edges.append(list(edge))

            extra_edges -= 1

        degrees = {
            node: 0
            for node in nodes
        }

        for source, target in edges:
            degrees[source] += 1
            degrees[target] += 1

        min_neighbors = min(degrees.values())
        max_neighbors = max(degrees.values())

    else:
        raise ValueError(
            f"Topologia inválida: {topology}"
        )

    config = {
        "num_nodes": num_nodes,
        "min_neighbors": min_neighbors,
        "max_neighbors": max_neighbors,
        "resources": resources,
        "edges": edges
    }

    network = P2PNetwork(config)

    validator = NetworkValidator(network)

    if not validator.validate():
        raise ValueError(
            f"Rede inválida: {validator.get_errors()}"
        )

    return network

# EXECUÇÃO DOS EXPERIMENTOS

def run_experiments():
    rng = random.Random(RANDOM_SEED)

    random.seed(RANDOM_SEED)

    results = []

    total_experiments = (
        len(TOPOLOGIES)
        * len(NETWORK_SIZES)
        * len(TTL_VALUES)
        * len(ALGORITHMS)
        * REPETITIONS
    )

    completed = 0

    for topology in TOPOLOGIES:
        for num_nodes in NETWORK_SIZES:

            network = generate_network(
                topology,
                num_nodes,
                rng
            )

            nodes = network.get_nodes()

            queries = []

            for repetition in range(REPETITIONS):
                source_node, target_node = rng.sample(
                    nodes,
                    2
                )

                resource_id = network.get_resources(
                    target_node
                )[0]

                queries.append((
                    source_node,
                    resource_id
                ))

            for ttl in TTL_VALUES:

                for repetition, query in enumerate(
                    queries,
                    start=1
                ):
                    source_node, resource_id = query

                    for algorithm_name, algorithm in (
                        ALGORITHMS.items()
                    ):
                        result = algorithm(
                            network,
                            source_node,
                            resource_id,
                            ttl
                        )

                        results.append({
                            "topology": topology,
                            "num_nodes": num_nodes,
                            "num_edges": network.get_num_edges(),
                            "algorithm": algorithm_name,
                            "ttl": ttl,
                            "repetition": repetition,
                            "source_node": source_node,
                            "resource_id": resource_id,
                            "found": result["found"],
                            "found_node": result["found_node"],
                            "search_messages": result[
                                "search_messages"
                            ],
                            "response_messages": result[
                                "response_messages"
                            ],
                            "total_messages": result[
                                "total_messages"
                            ],
                            "nodes_involved": result[
                                "nodes_involved"
                            ]
                        })

                        completed += 1

                print(
                    f"[{completed}/{total_experiments}] "
                    f"Topologia: {topology} | "
                    f"Nós: {num_nodes} | "
                    f"TTL: {ttl}"
                )

    return results

# CONSOLIDAÇÃO DOS RESULTADOS

def summarize_results(results):
    groups = defaultdict(list)

    for result in results:
        key = (
            result["topology"],
            result["num_nodes"],
            result["algorithm"],
            result["ttl"]
        )

        groups[key].append(result)

    summary = []

    for key, group in groups.items():
        topology, num_nodes, algorithm, ttl = key

        total_searches = len(group)

        successful_searches = sum(
            result["found"]
            for result in group
        )

        failed_searches = (
            total_searches - successful_searches
        )

        success_rate = (
            successful_searches / total_searches
        ) * 100

        average_search_messages = mean(
            result["search_messages"]
            for result in group
        )

        average_response_messages = mean(
            result["response_messages"]
            for result in group
        )

        average_messages = mean(
            result["total_messages"]
            for result in group
        )

        average_nodes = mean(
            result["nodes_involved"]
            for result in group
        )

        summary.append({
            "topology": topology,
            "num_nodes": num_nodes,
            "algorithm": algorithm,
            "ttl": ttl,
            "total_searches": total_searches,
            "successful_searches": successful_searches,
            "failed_searches": failed_searches,
            "success_rate": round(success_rate, 2),
            "average_search_messages": round(
                average_search_messages, 2
            ),
            "average_response_messages": round(
                average_response_messages, 2
            ),
            "average_messages": round(
                average_messages, 2
            ),
            "average_nodes": round(
                average_nodes, 2
            )
        })

    return summary

# EXPORTAÇÃO DOS RESULTADOS

def export_csv(data, file_path):
    if not data:
        return

    with open(
        file_path,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(data[0].keys())
        )

        writer.writeheader()
        writer.writerows(data)

    print(f"Arquivo gerado: {file_path.name}")

# GERAÇÃO DOS GRÁFICOS

def generate_chart(
    summary,
    metric,
    ylabel,
    title,
    filename
):
    figure, axes = plt.subplots(
        nrows=len(TOPOLOGIES),
        ncols=len(NETWORK_SIZES),
        figsize=(16, 14)
    )

    colors = {
        "flooding": "#2563eb",
        "random_walk": "#16a34a"
    }

    labels = {
        "flooding": "Flooding",
        "random_walk": "Random Walk"
    }

    for row, topology in enumerate(TOPOLOGIES):
        for col, num_nodes in enumerate(NETWORK_SIZES):

            axis = axes[row][col]

            for algorithm in ALGORITHMS:

                filtered = [
                    result
                    for result in summary
                    if (
                        result["topology"] == topology
                        and result["num_nodes"] == num_nodes
                        and result["algorithm"] == algorithm
                    )
                ]

                filtered.sort(
                    key=lambda result: result["ttl"]
                )

                x = [
                    result["ttl"]
                    for result in filtered
                ]

                y = [
                    result[metric]
                    for result in filtered
                ]

                axis.plot(
                    x,
                    y,
                    marker="o",
                    linewidth=2,
                    color=colors[algorithm],
                    label=labels[algorithm]
                )

            axis.set_title(
                f"{TOPOLOGY_NAMES[topology]} - "
                f"{num_nodes} nós"
            )

            axis.set_xlabel("TTL")
            axis.set_ylabel(ylabel)
            axis.set_xticks(TTL_VALUES)
            axis.grid(True, alpha=0.3)
            axis.set_ylim(bottom=0)

            if metric == "success_rate":
                axis.set_ylim(0, 105)

            axis.legend(fontsize=8)

    figure.suptitle(
        title,
        fontsize=18,
        fontweight="bold"
    )

    figure.tight_layout(
        rect=[0, 0, 1, 0.96]
    )

    file_path = CHARTS_DIR / filename

    figure.savefig(
        file_path,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(figure)

    print(f"Gráfico gerado: {filename}")


def generate_charts(summary):
    generate_chart(
        summary,
        metric="average_messages",
        ylabel="Média de mensagens",
        title="Comparação de mensagens trocadas",
        filename="average_messages.png"
    )

    generate_chart(
        summary,
        metric="average_nodes",
        ylabel="Média de nós envolvidos",
        title="Comparação de nós envolvidos",
        filename="average_nodes.png"
    )

    generate_chart(
        summary,
        metric="success_rate",
        ylabel="Taxa de sucesso (%)",
        title="Comparação da taxa de sucesso",
        filename="success_rate.png"
    )

# EXIBIÇÃO DOS RESULTADOS GERAIS

def show_general_results(results):
    print("\n" + "=" * 60)
    print("RESULTADOS GERAIS")
    print("=" * 60)

    for algorithm in ALGORITHMS:

        filtered = [
            result
            for result in results
            if result["algorithm"] == algorithm
        ]

        total = len(filtered)

        successful = sum(
            result["found"]
            for result in filtered
        )

        failed = total - successful

        success_rate = (
            successful / total
        ) * 100

        average_messages = mean(
            result["total_messages"]
            for result in filtered
        )

        average_nodes = mean(
            result["nodes_involved"]
            for result in filtered
        )

        print(f"\nAlgoritmo: {algorithm}")
        print(f"Total de buscas: {total}")
        print(f"Buscas bem-sucedidas: {successful}")
        print(f"Buscas sem sucesso: {failed}")
        print(f"Taxa de sucesso: {success_rate:.2f}%")

        print(
            f"Média de mensagens: "
            f"{average_messages:.2f}"
        )

        print(
            f"Média de nós envolvidos: "
            f"{average_nodes:.2f}"
        )

# FUNÇÃO PRINCIPAL

def main():
    print("=" * 60)
    print("BENCHMARK DE BUSCA EM REDES P2P")
    print("=" * 60)

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    CHARTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    print("\nIniciando experimentos...\n")

    results = run_experiments()

    summary = summarize_results(results)

    print("\nExportando resultados...\n")

    export_csv(
        results,
        RESULTS_DIR / "raw_results.csv"
    )

    export_csv(
        summary,
        RESULTS_DIR / "summary_results.csv"
    )

    print("\nGerando gráficos...\n")

    generate_charts(summary)

    show_general_results(results)

    print("\n" + "=" * 60)
    print("BENCHMARK FINALIZADO")
    print("=" * 60)

    print(f"Total de buscas: {len(results)}")
    print(f"Total de cenários: {len(summary)}")
    print(f"Resultados salvos em: {RESULTS_DIR}")


if __name__ == "__main__":
    main()