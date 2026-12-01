from pathlib import Path

import pytest

from src.network import P2PNetwork
from src.validator import NetworkValidator
from src.algorithms.flooding import flooding
from src.algorithms.random_walk import random_walk

BASE_DIR = Path(__file__).resolve().parent.parent

TOPOLOGIES = [
    ("ring", 12, 12),
    ("star", 12, 11),
    ("mesh", 12, 66),
    ("random", 12, 18)
]


@pytest.mark.parametrize(
    "topology, expected_nodes, expected_edges",
    TOPOLOGIES
)
def test_topology_configuration(
    topology,
    expected_nodes,
    expected_edges
):
    config_path = (
        BASE_DIR / "configs" / f"{topology}.json"
    )

    network = P2PNetwork.from_json(config_path)

    validator = NetworkValidator(network)

    assert validator.validate() is True
    assert validator.get_errors() == []

    assert len(network.get_nodes()) == expected_nodes
    assert network.get_num_edges() == expected_edges


@pytest.mark.parametrize(
    "topology",
    ["ring", "star", "mesh", "random"]
)
def test_flooding_in_topologies(topology):
    config_path = (
        BASE_DIR / "configs" / f"{topology}.json"
    )

    network = P2PNetwork.from_json(config_path)

    result = flooding(
        network,
        "n1",
        "r12",
        12
    )

    assert result["found"] is True
    assert result["found_node"] == "n12"

    assert result["path"][0] == "n1"
    assert result["path"][-1] == "n12"

    assert result["total_messages"] == (
        result["search_messages"]
        + result["response_messages"]
    )

    assert 1 <= result["nodes_involved"] <= 12


@pytest.mark.parametrize(
    "topology",
    ["ring", "star", "mesh", "random"]
)
def test_random_walk_in_topologies(topology):
    config_path = (
        BASE_DIR / "configs" / f"{topology}.json"
    )

    network = P2PNetwork.from_json(config_path)

    ttl = 10

    result = random_walk(
        network,
        "n1",
        "r12",
        ttl
    )

    assert result["search_messages"] <= ttl

    assert result["total_messages"] == (
        result["search_messages"]
        + result["response_messages"]
    )

    assert 1 <= result["nodes_involved"] <= 12

    if result["found"]:
        assert result["found_node"] == "n12"
        assert result["path"][0] == "n1"
        assert result["path"][-1] == "n12"

        assert result["response_messages"] == (
            len(result["path"]) - 1
        )

        assert result["search_messages"] == (
            len(result["path"]) - 1
        )

        assert result["nodes_involved"] == len(
            set(result["path"])
        )

    else:
        assert result["found_node"] is None
        assert result["response_messages"] == 0
        assert result["search_messages"] == ttl
