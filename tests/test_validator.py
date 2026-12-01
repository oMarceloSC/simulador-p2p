
import pytest

from src.network import P2PNetwork
from src.validator import NetworkValidator


@pytest.fixture
def valid_config():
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


def test_valid_network(valid_config):
    network = P2PNetwork(valid_config)
    validator = NetworkValidator(network)

    assert validator.validate() is True
    assert validator.get_errors() == []


def test_disconnected_network(valid_config):
    valid_config["edges"] = [
        ["n1", "n2"],
        ["n3", "n4"]
    ]

    network = P2PNetwork(valid_config)
    validator = NetworkValidator(network)

    assert validator.validate() is False
    assert "A rede está particionada." in validator.get_errors()


def test_min_neighbors(valid_config):
    valid_config["min_neighbors"] = 3
    valid_config["max_neighbors"] = 3

    network = P2PNetwork(valid_config)
    validator = NetworkValidator(network)

    assert validator.validate() is False

    assert any(
        "abaixo do mínimo" in error
        for error in validator.get_errors()
    )


def test_max_neighbors(valid_config):
    valid_config["edges"].append(["n1", "n3"])

    network = P2PNetwork(valid_config)
    validator = NetworkValidator(network)

    assert validator.validate() is False

    assert any(
        "acima do máximo" in error
        for error in validator.get_errors()
    )


def test_node_without_resources(valid_config):
    valid_config["resources"]["n2"] = []

    network = P2PNetwork(valid_config)
    validator = NetworkValidator(network)

    assert validator.validate() is False

    assert (
        "O nó n2 não possui recursos."
        in validator.get_errors()
    )


def test_self_loop(valid_config):
    valid_config["edges"].append(["n1", "n1"])

    network = P2PNetwork(valid_config)
    validator = NetworkValidator(network)

    assert validator.validate() is False

    assert (
        "O nó n1 possui uma aresta para si mesmo."
        in validator.get_errors()
    )


def test_repeated_validation(valid_config):
    valid_config["resources"]["n2"] = []

    network = P2PNetwork(valid_config)
    validator = NetworkValidator(network)

    validator.validate()
    first_errors = validator.get_errors()

    validator.validate()
    second_errors = validator.get_errors()

    assert first_errors == second_errors
