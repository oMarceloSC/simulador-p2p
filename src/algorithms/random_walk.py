import random

from src.network import P2PNetwork

def random_walk(
    network: P2PNetwork,
    node_id: str,
    resource_id: str,
    ttl: int
):
    if not network.has_node(node_id):
        raise ValueError(f"Nó inexistente: {node_id}")

    if type(ttl) is not int or ttl < 0:
        raise ValueError(
            "O TTL deve ser um inteiro não negativo."
        )

    current_node = node_id
    current_ttl = ttl

    path = [node_id]
    involved_nodes = {node_id}

    search_messages = 0
    response_messages = 0

    found_node = None

    while True:
        if network.has_resource(current_node, resource_id):
            found_node = current_node
            response_messages = len(path) - 1
            break

        if current_ttl == 0:
            break

        neighbors = network.get_neighbors(current_node)

        if not neighbors:
            break

        next_node = random.choice(neighbors)

        search_messages += 1
        current_ttl -= 1

        current_node = next_node

        path.append(current_node)
        involved_nodes.add(current_node)

    return {
        "algorithm": "random_walk",
        "source_node": node_id,
        "resource_id": resource_id,
        "ttl": ttl,
        "found": found_node is not None,
        "found_node": found_node,
        "path": path if found_node is not None else [],
        "search_messages": search_messages,
        "response_messages": response_messages,
        "total_messages": (
            search_messages + response_messages
        ),
        "nodes_involved": len(involved_nodes)
    }