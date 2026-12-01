import json
import networkx as nx


class P2PNetwork:

    def __init__(self, config):
        self.num_nodes = config["num_nodes"]
        self.min_neighbors = config["min_neighbors"]
        self.max_neighbors = config["max_neighbors"]

        self.graph = nx.Graph()

        self._build_network(config)

    @classmethod
    def from_json(cls, file_path):
        with open(file_path, "r", encoding="utf-8") as file:
            config = json.load(file)

        return cls(config)

    def _build_network(self, config):
        for i in range(1, self.num_nodes + 1):
            node_id = f"n{i}"

            resources = config["resources"].get(node_id, [])

            self.graph.add_node(
                node_id,
                resources=resources
            )

        for source, target in config["edges"]:
            if source not in self.graph or target not in self.graph:
                raise ValueError(
                    f"Aresta contém nó inexistente: {source}, {target}"
                )

            self.graph.add_edge(source, target)

    def get_nodes(self):
        return list(self.graph.nodes)

    def get_neighbors(self, node_id):
        return list(self.graph.neighbors(node_id))

    def get_resources(self, node_id):
        return self.graph.nodes[node_id]["resources"]

    def has_resource(self, node_id, resource_id):
        return resource_id in self.get_resources(node_id)

    def has_node(self, node_id):
        return self.graph.has_node(node_id)

    def get_num_edges(self):
        return self.graph.number_of_edges()

    def get_degree(self, node_id):
        return self.graph.degree(node_id)