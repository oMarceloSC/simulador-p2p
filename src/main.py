from pathlib import Path

from src.network import P2PNetwork
from src.validator import NetworkValidator
from src.algorithms.flooding import flooding
from src.algorithms.random_walk import random_walk

def main():
    config_path = (
        Path(__file__).resolve().parent.parent
        / "configs"
        / "ring.json"
    )

    network = P2PNetwork.from_json(config_path)

    print("SIMULADOR DE BUSCA EM REDES P2P")

    validator = NetworkValidator(network)

    print("\nVALIDAÇÃO DA REDE")

    if not validator.validate():
        print("Configuração inválida!")

        for error in validator.get_errors():
            print(f"- {error}")

        return

    print("Configuração válida!")

    print(f"\nQuantidade de nós: {network.num_nodes}")
    print(f"Quantidade de arestas: {network.get_num_edges()}")
    print(f"Mínimo de vizinhos: {network.min_neighbors}")
    print(f"Máximo de vizinhos: {network.max_neighbors}")

    print("\nESTRUTURA DA REDE")

    for node_id in network.get_nodes():
        print(
            f"{node_id} | "
            f"Vizinhos: {network.get_neighbors(node_id)} | "
            f"Recursos: {network.get_resources(node_id)}"
        )

    print("\nALGORITMOS DISPONÍVEIS")
    print("1 - Flooding")
    print("2 - Random Walk")

    option = input("Escolha o algoritmo: ").strip()

    algorithms = {
        "1": flooding,
        "2": random_walk
    }

    if option not in algorithms:
        print("Algoritmo inválido!")
        return

    algorithm = algorithms[option]

    node_id = input("Nó de origem: ").strip()
    resource_id = input("Recurso procurado: ").strip()

    try:
        ttl = int(input("TTL: "))

        result = algorithm(
            network,
            node_id,
            resource_id,
            ttl
        )

        print("\nRESULTADO DA BUSCA")

        for key, value in result.items():
            print(f"{key}: {value}")

    except ValueError as error:
        print(f"Erro: {error}")


if __name__ == "__main__":
    main()