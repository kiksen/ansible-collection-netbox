# kiksen.netbox.interface_facts

Read the interfaces of a NetBox device and return them grouped by kind

NetBox is only read (environment NETBOX_ENDPOINT and NETBOX_TOKEN). Counterpart of kiksen.netconf.port_facts, but for the wanted state in NetBox.

Return values (set with set_fact):

interface_facts_all (list of dict): every interface that is not skipped; fields are listed below.

interface_facts_access (list of dict): entries of kind access.

interface_facts_trunk (list of dict): entries of kind trunk.

interface_facts_member (list of dict): entries of kind member (port-channel members).

interface_facts_channel (list of dict): entries of kind channel (Port-channel interfaces), sorted by channel number. Full entries, use it to see what NetBox wants.

interface_facts_unconfigured (list of dict): entries of kind unconfigured (no mode, no LAG).

interface_facts_channel_names (list of str): names of all port-channels, e.g. Port-channel1, Port-channel2, sorted by number. Compare with the channels of the switch to find unwanted ones.

interface_facts_interfaces (list of dict): the raw NetBox interfaces (internal, unfiltered).

Interfaces that are skipped: management-only ports, types in interface_facts_ignored_types, stack ports (type cisco-stack*), and LAGs whose name is not Port-channelN.

kind is decided in this order: LAG named Port-channelN -> channel; has a LAG -> member (even if it also has a mode); mode access -> access; mode tagged or tagged-all -> trunk; otherwise unconfigured.

Fields of every entry (all fields are always present, a field that does not apply is null):

interface (str): full name, e.g. GigabitEthernet1/0/6 or Port-channel2.

device (str or null): NetBox device (the stack member) that owns the interface.

kind (str): access, trunk, member, channel or unconfigured.

mode (str or null): the 802.1Q mode in NetBox: access, tagged, tagged-all or null. A channel can have no mode.

description (str or null): interface description.

enabled (bool): false if the interface is disabled in NetBox.

untagged_vlan (int or null): VLAN id of the access VLAN (access) or the native VLAN (tagged), null if not set.

tagged_vlans (list of int or null): tagged VLAN ids, sorted. The native VLAN is not part of it. null unless mode is tagged.

tagged_vlans_string (str or null): the VLANs a trunk allows, with runs merged and the native VLAN added, e.g. 1-5,10. 'all' for tagged-all, null for every other mode.

lag (str or null): name of the LAG the interface belongs to.

channel_group (int or null): channel number: the own number of a channel, the number of the LAG of a member, null for every other kind.
custom_fields (dict): the custom fields of the interface in NetBox as name -> value (null values included); empty dict if there are none.

## Parameters

| Name | Type | Required | Default | Description |
| --- | --- | --- | --- | --- |
| `interface_facts_device` | str | yes |  | Name of the NetBox device. For a device in a virtual chassis the interfaces of all members are read. The role fails if the name is not unique or a member returns no interface. |
| `interface_facts_ignored_types` | list | no | `['lag', 'virtual']` | NetBox interface types that are not returned as physical ports. LAGs named Port-channelN are always returned as channel. |
| `interface_facts_max_age_seconds` | int | no | `None` | Only interfaces changed in the last N seconds are read from NetBox; null or 0 reads all. |

## Example

```yaml
- ansible.builtin.include_role:
    name: kiksen.netbox.interface_facts
  vars:
    interface_facts_device: <value>
```

The full specification is in `meta/argument_specs.yml` (`ansible-doc -t role kiksen.netbox.interface_facts`).
