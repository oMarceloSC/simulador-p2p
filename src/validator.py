import networkx as nx

from src.network import P2PNetwork

class NetworkValidator:

    def __init__(self, network: P2PNetwork):
        self.network = network
        self.errors = []

    def _validate_connectivity(self):
        if self.network.graph.number_of_nodes() == 0:
            self.errors.append("A rede não possui nós.")
            return

        if not nx.is_connected(self.network.graph):
            self.errors.append(
                "A rede está particionada."
            )

    def _validate_neighbors(self):
        for node_id in self.network.get_nodes():
            degree = self.network.get_degree(node_id)

            if degree < self.network.min_neighbors:
                self.errors.append(
                    f"O nó {node_id} possui {degree} vizinhos, "
                    f"abaixo do mínimo permitido "
                    f"({self.network.min_neighbors})."
                )

            if degree > self.network.max_neighbors:
                self.errors.append(
                    f"O nó {node_id} possui {degree} vizinhos, "
                    f"acima do máximo permitido "
                    f"({self.network.max_neighbors})."
                )

    def _validate_resources(self):
        for node_id in self.network.get_nodes():
            resources = self.network.get_resources(node_id)

            if not resources:
                self.errors.append(
                    f"O nó {node_id} não possui recursos."
                )

    def _validate_self_loops(self):
        for source, target in self.network.graph.edges():
            if source == target:
                self.errors.append(
                    f"O nó {source} possui uma aresta "
                    "para si mesmo."
                )

    def validate(self):
        self.errors.clear()

        self._validate_connectivity()
        self._validate_neighbors()
        self._validate_resources()
        self._validate_self_loops()

        return len(self.errors) == 0

    def get_errors(self):
        return self.errors.copy()
