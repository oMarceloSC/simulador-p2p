from collections import deque
from src.network import P2PNetwork

def flooding(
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

    queue = deque([(node_id, ttl, [node_id])])

    visited = {node_id}
    involved_nodes = {node_id}

    search_messages = 0
    response_messages = 0

    found_node = None
    found_path = []

    while queue:
        current_node, current_ttl, path = queue.popleft()

        if network.has_resource(current_node, resource_id):
            found_node = current_node
            found_path = path

            response_messages = len(path) - 1

            break

        if current_ttl == 0:
            continue

        previous_node = path[-2] if len(path) > 1 else None

        for neighbor in network.get_neighbors(current_node):
            if neighbor == previous_node:
                continue

            search_messages += 1
            involved_nodes.add(neighbor)

            if neighbor in visited:
                continue

            visited.add(neighbor)

            queue.append((
                neighbor,
                current_ttl - 1,
                path + [neighbor]
            ))

    return {
        "algorithm": "flooding",
        "source_node": node_id,
        "resource_id": resource_id,
        "ttl": ttl,
        "found": found_node is not None,
        "found_node": found_node,
        "path": found_path,
        "search_messages": search_messages,
        "response_messages": response_messages,
        "total_messages": (
            search_messages + response_messages
        ),
        "nodes_involved": len(involved_nodes)
    }