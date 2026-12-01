from pathlib import Path

from src.network import P2PNetwork
from src.validator import NetworkValidator
from src.algorithms.flooding import flooding
from src.algorithms.random_walk import random_walk
from src.visualization import visualize_network

BASE_DIR = Path(__file__).resolve().parent.parent

TOPOLOGIES = {
    "1": "ring",
    "2": "star",
    "3": "mesh",
    "4": "random"
}

ALGORITHMS = {
    "1": flooding,
    "2": random_walk
}


def select_topology():
    while True:
        print("\nTOPOLOGIAS DISPONÍVEIS")
        print("1 - Anel")
        print("2 - Estrela")
        print("3 - Malha completa")
        print("4 - Aleatória")
        print("0 - Sair")

        option = input("\nEscolha a topologia: ").strip()

        if option == "0":
            return None, None

        if option not in TOPOLOGIES:
            print("Opção inválida!")
            continue

        topology = TOPOLOGIES[option]

        config_path = (
            BASE_DIR
            / "configs"
            / f"{topology}.json"
        )

        try:
            network = P2PNetwork.from_json(config_path)

            validator = NetworkValidator(network)

            if not validator.validate():
                print("\nConfiguração inválida!")

                for error in validator.get_errors():
                    print(f"- {error}")

                continue

            print("\nConfiguração válida!")

            return network, topology

        except (OSError, ValueError, KeyError, TypeError) as error:
            print(f"Erro ao carregar a rede: {error}")


def show_network(network):
    print("\nINFORMAÇÕES DA REDE")

    print(f"Quantidade de nós: {network.num_nodes}")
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


def show_result(result):
    print("\nRESULTADO DA BUSCA")

    print(f"Algoritmo: {result['algorithm']}")
    print(f"Nó de origem: {result['source_node']}")
    print(f"Recurso procurado: {result['resource_id']}")
    print(f"TTL inicial: {result['ttl']}")

    if result["found"]:
        print("Recurso encontrado: Sim")
        print(f"Nó encontrado: {result['found_node']}")

        path = " -> ".join(result["path"])
        print(f"Caminho: {path}")

    else:
        print("Recurso encontrado: Não")

    print(
        f"Mensagens de busca: "
        f"{result['search_messages']}"
    )

    print(
        f"Mensagens de resposta: "
        f"{result['response_messages']}"
    )

    print(
        f"Total de mensagens: "
        f"{result['total_messages']}"
    )

    print(
        f"Nós envolvidos: "
        f"{result['nodes_involved']}"
    )


def execute_search(network, topology):
    print("\nALGORITMOS DISPONÍVEIS")
    print("1 - Flooding")
    print("2 - Random Walk")
    print("0 - Voltar")

    option = input("\nEscolha o algoritmo: ").strip()

    if option == "0":
        return

    if option not in ALGORITHMS:
        print("Algoritmo inválido!")
        return

    algorithm = ALGORITHMS[option]

    node_id = input("Nó de origem: ").strip()
    resource_id = input("Recurso procurado: ").strip()

    if not resource_id:
        print("Informe um recurso válido!")
        return

    try:
        ttl = int(input("TTL: "))

        result = algorithm(
            network,
            node_id,
            resource_id,
            ttl
        )

        show_result(result)

        visualize = input(
            "\nVisualizar resultado? (s/n): "
        ).strip().lower()

        if visualize == "s":
            visualize_network(
                network,
                topology,
                result
            )

    except ValueError as error:
        print(f"Erro: {error}")


def network_menu(network, topology):
    while True:
        print(f"TOPOLOGIA ATUAL: {topology.upper()}")

        print("1 - Exibir estrutura da rede")
        print("2 - Visualizar rede")
        print("3 - Executar busca")
        print("4 - Alterar topologia")
        print("0 - Encerrar")

        option = input("\nEscolha uma opção: ").strip()

        if option == "1":
            show_network(network)

        elif option == "2":
            visualize_network(network, topology)

        elif option == "3":
            execute_search(network, topology)

        elif option == "4":
            return True

        elif option == "0":
            return False

        else:
            print("Opção inválida!")


def main():
    print("SIMULADOR DE BUSCA EM REDES P2P")

    while True:
        network, topology = select_topology()

        if network is None:
            break

        change_topology = network_menu(
            network,
            topology
        )

        if not change_topology:
            break

    print("\nSimulador encerrado!")


if __name__ == "__main__":
    main()