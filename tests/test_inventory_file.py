"""Tests for the NetBox inventory file."""

from pathlib import Path

import yaml

_FILE = Path(__file__).parent.parent / "inventory" / "netbox_nb_inventory.yml"


def test_inventory_uses_nb_inventory_plugin() -> None:
    """The inventory file is a netbox.netbox.nb_inventory config with the group switches."""
    config = yaml.safe_load(_FILE.read_text())
    assert config["plugin"] == "netbox.netbox.nb_inventory"
    assert "switches" in config["groups"]
    assert config["compose"]["netbox_device"] == "name"
