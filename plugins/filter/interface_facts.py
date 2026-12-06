"""Jinja filter: sort NetBox interfaces by kind and normalize their fields."""

import re
from collections.abc import Iterable, Mapping
from typing import Any, Final, TypedDict

from ansible.errors import AnsibleFilterError

type NetBoxInterface = Mapping[str, Any]

CHANNEL_NAME: Final = re.compile(r"^Port-channel([0-9]+)$")
STACK_TYPE: Final = re.compile(r"^cisco-stack")
DEFAULT_IGNORED_TYPES: Final = ("lag", "virtual")


class InterfaceFact(TypedDict):
    """One interface as returned by the filter; every field is always present."""

    interface: str
    device: str | None
    kind: str
    mode: str | None
    description: str | None
    enabled: bool
    untagged_vlan: int | None
    tagged_vlans: list[int] | None
    tagged_vlans_string: str | None
    lag: str | None
    channel_group: int | None
    custom_fields: dict[str, Any]


def vlan_string(vlans: Iterable[int]) -> str:
    """Return VLAN ids as a sorted string with runs merged, e.g. 1-3,10."""
    ids = sorted(set(vlans))
    runs: list[list[int]] = []
    for vid in ids:
        if runs and vid == runs[-1][1] + 1:
            runs[-1][1] = vid
        else:
            runs.append([vid, vid])
    return ",".join(str(low) if low == high else f"{low}-{high}" for low, high in runs)


def _value(field: object) -> str | None:
    """Return the value of a NetBox choice field ({'value': ..}) or None."""
    if isinstance(field, Mapping):
        value = field.get("value")
        return str(value) if value is not None else None
    return None


def _kind(
    item: NetBoxInterface, mode: str | None, ignored: Iterable[str]
) -> str | None:
    """Return the kind of an interface, or None if it is skipped."""
    type_value = _value(item.get("type")) or ""
    name = str(item["name"])
    if type_value == "lag":
        return "channel" if CHANNEL_NAME.match(name) else None
    if item.get("mgmt_only") or type_value in ignored or STACK_TYPE.match(type_value):
        return None
    if item.get("lag"):
        return "member"
    if mode == "access":
        return "access"
    if mode in ("tagged", "tagged-all"):
        return "trunk"
    return "unconfigured"


def _channel_group(name: str, kind: str, lag_name: str | None) -> int | None:
    """Return the port-channel number of a channel (its own) or a member (its LAG)."""
    source = name if kind == "channel" else lag_name if kind == "member" else None
    return int(re.sub(r"[^0-9]", "", source)) if source else None


def _fact(item: NetBoxInterface, kind: str, mode: str | None) -> InterfaceFact:
    """Build the normalized entry of one interface."""
    untagged = item.get("untagged_vlan")
    native = int(untagged["vid"]) if untagged else None
    tagged = sorted(int(vlan["vid"]) for vlan in item.get("tagged_vlans") or [])
    lag = item.get("lag")
    lag_name = str(lag["name"]) if lag else None
    device = item.get("device")
    if mode == "tagged":
        vlans: list[int] | None = tagged
        allowed: str | None = vlan_string([*tagged, *([native] if native else [])])
    else:
        vlans = None
        allowed = "all" if mode == "tagged-all" else None
    return {
        "interface": str(item["name"]),
        "device": str(device["name"]) if device else None,
        "kind": kind,
        "mode": mode,
        "description": item.get("description") or None,
        "enabled": bool(item.get("enabled", True)),
        "untagged_vlan": native,
        "tagged_vlans": vlans,
        "tagged_vlans_string": allowed,
        "lag": lag_name,
        "channel_group": _channel_group(str(item["name"]), kind, lag_name),
        "custom_fields": dict(item.get("custom_fields") or {}),
    }


def interface_facts(
    interfaces: Iterable[NetBoxInterface],
    ignored_types: Iterable[str] = DEFAULT_IGNORED_TYPES,
) -> list[InterfaceFact]:
    """Return the NetBox interfaces with kind and normalized fields.

    Skipped: management ports, ignored and stack types, LAGs not named Port-channelN.
    Example: ``nb_interfaces | kiksen.netbox.interface_facts(['lag', 'virtual'])``.
    """
    ignored = tuple(ignored_types)
    facts: list[InterfaceFact] = []
    try:
        for item in interfaces:
            mode = _value(item.get("mode"))
            kind = _kind(item, mode, ignored)
            if kind is not None:
                facts.append(_fact(item, kind, mode))
    except (KeyError, TypeError, ValueError) as err:
        raise AnsibleFilterError(f"interface_facts: {err!r}") from err
    return facts


class FilterModule:
    """Register the filter with Ansible."""

    def filters(self) -> dict[str, object]:
        """Return the available filters."""
        return {"interface_facts": interface_facts}
