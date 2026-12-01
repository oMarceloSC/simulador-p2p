import json
import pytest

from src.network import P2PNetwork

@pytest.fixture
def config():
    return {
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


@pytest.fixture
def network(config):
    return P2PNetwork(config)


def test_network_creation(network):
    assert network.num_nodes == 4
    assert network.min_neighbors == 2
    assert network.max_neighbors == 2


def test_get_nodes(network):
    assert set(network.get_nodes()) == {
        "n1", "n2", "n3", "n4"
    }


def test_get_neighbors(network):
    assert set(network.get_neighbors("n1")) == {
        "n2", "n4"
    }


def test_get_resources(network):
    assert network.get_resources("n1") == ["r1"]


def test_has_resource(network):
    assert network.has_resource("n1", "r1") is True


def test_missing_resource(network):
    assert network.has_resource("n1", "r99") is False


def test_has_node(network):
    assert network.has_node("n1") is True


def test_missing_node(network):
    assert network.has_node("n99") is False


def test_get_num_edges(network):
    assert network.get_num_edges() == 4


def test_get_degree(network):
    for node_id in network.get_nodes():
        assert network.get_degree(node_id) == 2


def test_invalid_edge(config):
    config["edges"].append(["n1", "n99"])

    with pytest.raises(ValueError):
        P2PNetwork(config)


def test_load_network_from_json(config, tmp_path):
    config_path = tmp_path / "network.json"

    with open(config_path, "w", encoding="utf-8") as file:
        json.dump(config, file)

    network = P2PNetwork.from_json(config_path)

    assert network.num_nodes == 4
    assert network.get_num_edges() == 4
    assert network.has_resource("n1", "r1") is True
