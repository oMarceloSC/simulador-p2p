import pytest

from src.network import P2PNetwork
from src.algorithms.flooding import flooding

@pytest.fixture
def network():
    config = {
        "num_nodes": 4,
        "min_neighbors": 2,
        "max_neighbors": 2,
        "resources": {
            "n1": ["r1"],
            "n2": ["r2"],
            "n3": ["r3"],
            "n4": ["r4"]
        },
        "edges": [
            ["n1", "n2"],
            ["n2", "n3"],
            ["n3", "n4"],
            ["n4", "n1"]
        ]
    }

    return P2PNetwork(config)


def test_flooding_resource_found(network):
    result = flooding(network, "n1", "r3", 2)

    assert result["found"] is True
    assert result["found_node"] == "n3"
    assert result["response_messages"] == 2
    assert result["total_messages"] == 6
    assert result["nodes_involved"] == 4


def test_flooding_local_resource(network):
    result = flooding(network, "n1", "r1", 0)

    assert result["found"] is True
    assert result["found_node"] == "n1"
    assert result["total_messages"] == 0
    assert result["nodes_involved"] == 1


def test_flooding_resource_not_found(network):
    result = flooding(network, "n1", "r99", 5)

    assert result["found"] is False
    assert result["found_node"] is None
    assert result["response_messages"] == 0
    assert result["nodes_involved"] == 4


def test_flooding_ttl_limit(network):
    result = flooding(network, "n1", "r3", 1)

    assert result["found"] is False
    assert result["total_messages"] == 2
    assert result["nodes_involved"] == 3


def test_flooding_zero_ttl(network):
    result = flooding(network, "n1", "r2", 0)

    assert result["found"] is False
    assert result["total_messages"] == 0
    assert result["nodes_involved"] == 1


def test_flooding_invalid_node(network):
    with pytest.raises(ValueError):
        flooding(network, "n99", "r1", 3)


def test_flooding_invalid_ttl(network):
    with pytest.raises(ValueError):
        flooding(network, "n1", "r3", -1)


def test_flooding_without_cache(network):
    first_result = flooding(network, "n1", "r3", 2)
    second_result = flooding(network, "n1", "r3", 2)

    assert first_result == second_result