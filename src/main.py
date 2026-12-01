
from pathlib import Path

from src.network import P2PNetwork
from src.validator import NetworkValidator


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

    print("\nTESTE DE RECURSOS")
    print(f"n1 possui r1? {network.has_resource('n1', 'r1')}")
    print(f"n1 possui r5? {network.has_resource('n1', 'r5')}")


if __name__ == "__main__":
    main()
