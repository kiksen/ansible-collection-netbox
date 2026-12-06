"""Tests for the filter interface_facts."""

from typing import Any

import pytest
from ansible.errors import AnsibleFilterError
from interface_facts import interface_facts, vlan_string


def _iface(name: str, **fields: Any) -> dict[str, Any]:
    """Build a NetBox interface as the API returns it."""
    base: dict[str, Any] = {
        "name": name,
        "type": {"value": "1000base-t"},
        "mgmt_only": False,
        "mode": None,
        "lag": None,
        "description": "",
        "enabled": True,
        "untagged_vlan": None,
        "tagged_vlans": [],
        "device": {"name": "sw1"},
    }
    return base | fields


def _by_name(facts: list[Any]) -> dict[str, Any]:
    """Index the facts by interface name."""
    return {fact["interface"]: fact for fact in facts}


@pytest.mark.parametrize(
    ("vlans", "expected"),
    [
        ([1, 2, 3, 4, 5], "1-5"),
        ([10, 1, 2, 3, 3], "1-3,10"),
        ([7], "7"),
        ([], ""),
    ],
)
def test_vlan_string(vlans: list[int], expected: str) -> None:
    """Runs are merged, ids are sorted and unique."""
    assert vlan_string(vlans) == expected


def test_kinds() -> None:
    """Every interface lands in one kind; a member wins over its own mode."""
    access_mode = {"value": "access"}
    interfaces = [
        _iface("Gi1/0/1", mode=access_mode, untagged_vlan={"vid": 10}),
        _iface("Gi1/0/2", mode={"value": "tagged"}, tagged_vlans=[{"vid": 20}]),
        _iface("Gi1/0/3", mode=access_mode, lag={"name": "Port-channel7"}),
        _iface("Gi1/0/4"),
        _iface("Port-channel7", type={"value": "lag"}, mode={"value": "tagged-all"}),
    ]
    kinds = {
        name: fact["kind"]
        for name, fact in _by_name(interface_facts(interfaces)).items()
    }
    assert kinds == {
        "Gi1/0/1": "access",
        "Gi1/0/2": "trunk",
        "Gi1/0/3": "member",
        "Gi1/0/4": "unconfigured",
        "Port-channel7": "channel",
    }


def test_skipped() -> None:
    """Management, virtual, stack ports and foreign LAG names are skipped."""
    interfaces = [
        _iface("Mgmt", mgmt_only=True),
        _iface("Vlan1", type={"value": "virtual"}),
        _iface("Stack1", type={"value": "cisco-stackwise-480"}),
        _iface("bond0", type={"value": "lag"}),
        _iface("Gi1/0/1"),
    ]
    assert [fact["interface"] for fact in interface_facts(interfaces)] == ["Gi1/0/1"]


def test_trunk_vlans() -> None:
    """The VLAN string merges runs and contains the native VLAN."""
    iface = _iface(
        "Gi1/0/2",
        mode={"value": "tagged"},
        untagged_vlan={"vid": 1},
        tagged_vlans=[{"vid": 4}, {"vid": 3}, {"vid": 2}, {"vid": 20}],
    )
    (fact,) = interface_facts([iface])
    assert fact["tagged_vlans"] == [2, 3, 4, 20]
    assert fact["tagged_vlans_string"] == "1-4,20"
    assert fact["untagged_vlan"] == 1


def test_tagged_all_and_access_vlans() -> None:
    """tagged-all is 'all'; access ports have no tagged VLANs."""
    facts = _by_name(
        interface_facts(
            [
                _iface("Gi1/0/1", mode={"value": "tagged-all"}),
                _iface("Gi1/0/2", mode={"value": "access"}, untagged_vlan={"vid": 10}),
            ]
        )
    )
    assert facts["Gi1/0/1"]["tagged_vlans_string"] == "all"
    assert facts["Gi1/0/1"]["tagged_vlans"] is None
    assert facts["Gi1/0/2"]["tagged_vlans_string"] is None
    assert facts["Gi1/0/2"]["untagged_vlan"] == 10


def test_member_channel_group() -> None:
    """A member carries the number of its LAG; other kinds carry none."""
    facts = _by_name(
        interface_facts(
            [
                _iface("Gi1/0/3", lag={"name": "Port-channel12"}),
                _iface("Gi1/0/4"),
            ]
        )
    )
    assert facts["Gi1/0/3"]["channel_group"] == 12
    assert facts["Gi1/0/3"]["lag"] == "Port-channel12"
    assert facts["Gi1/0/4"]["channel_group"] is None


def test_malformed_interface() -> None:
    """A malformed API item raises a filter error."""
    with pytest.raises(AnsibleFilterError):
        interface_facts([{"type": {"value": "1000base-t"}}])


def test_channel_group_of_channel() -> None:
    """A channel carries its own number, so channels can be sorted numerically."""
    facts = _by_name(
        interface_facts(
            [
                _iface("Port-channel10", type={"value": "lag"}),
                _iface("Port-channel2", type={"value": "lag"}),
            ]
        )
    )
    assert facts["Port-channel2"]["channel_group"] == 2
    assert facts["Port-channel10"]["channel_group"] == 10


def test_custom_fields() -> None:
    """Custom fields are passed through; a missing or null value gives an empty dict."""
    facts = _by_name(
        interface_facts(
            [
                _iface("Gi1/0/1", custom_fields={"owner": "net", "note": None}),
                _iface("Gi1/0/2", custom_fields=None),
                _iface("Gi1/0/3"),
            ]
        )
    )
    assert facts["Gi1/0/1"]["custom_fields"] == {"owner": "net", "note": None}
    assert facts["Gi1/0/2"]["custom_fields"] == {}
    assert facts["Gi1/0/3"]["custom_fields"] == {}
