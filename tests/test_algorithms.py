import pytest

from unittest.mock import patch
from src.network import P2PNetwork
from src.algorithms.flooding import flooding
from src.algorithms.random_walk import random_walk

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

# TESTES DO FLOODING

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

# TESTES DO RANDOM WALK

def test_random_walk_resource_found(network):
    with patch(
        "src.algorithms.random_walk.random.choice",
        side_effect=["n2", "n3"]
    ):
        result = random_walk(network, "n1", "r3", 2)

    assert result["found"] is True
    assert result["found_node"] == "n3"
    assert result["path"] == ["n1", "n2", "n3"]
    assert result["search_messages"] == 2
    assert result["response_messages"] == 2
    assert result["total_messages"] == 4
    assert result["nodes_involved"] == 3


def test_random_walk_local_resource(network):
    result = random_walk(network, "n1", "r1", 0)

    assert result["found"] is True
    assert result["found_node"] == "n1"
    assert result["total_messages"] == 0
    assert result["nodes_involved"] == 1


def test_random_walk_resource_not_found(network):
    result = random_walk(network, "n1", "r99", 5)

    assert result["found"] is False
    assert result["found_node"] is None
    assert result["search_messages"] == 5
    assert result["response_messages"] == 0
    assert result["total_messages"] == 5


def test_random_walk_ttl_limit(network):
    result = random_walk(network, "n1", "r3", 1)

    assert result["found"] is False
    assert result["total_messages"] == 1
    assert result["nodes_involved"] == 2


def test_random_walk_zero_ttl(network):
    result = random_walk(network, "n1", "r2", 0)

    assert result["found"] is False
    assert result["total_messages"] == 0
    assert result["nodes_involved"] == 1


def test_random_walk_invalid_node(network):
    with pytest.raises(ValueError):
        random_walk(network, "n99", "r1", 3)


def test_random_walk_invalid_ttl(network):
    with pytest.raises(ValueError):
        random_walk(network, "n1", "r3", -1)


def test_random_walk_repeated_nodes(network):
    with patch(
        "src.algorithms.random_walk.random.choice",
        side_effect=["n2", "n1", "n2", "n3"]
    ):
        result = random_walk(network, "n1", "r3", 4)

    assert result["found"] is True
    assert result["path"] == [
        "n1", "n2", "n1", "n2", "n3"
    ]
    assert result["search_messages"] == 4
    assert result["response_messages"] == 4
    assert result["total_messages"] == 8
    assert result["nodes_involved"] == 3


def test_random_walk_without_cache(network):
    with patch(
        "src.algorithms.random_walk.random.choice",
        side_effect=["n2", "n3", "n2", "n3"]
    ) as mock_choice:
        first_result = random_walk(
            network, "n1", "r3", 2
        )

        second_result = random_walk(
            network, "n1", "r3", 2
        )

    assert first_result == second_result
    assert second_result["total_messages"] == 4
    assert mock_choice.call_count == 4
