# kiksen.netbox.interfaces2switch

Write the interfaces of a NetBox device to the switch

NetBox is only read (environment NETBOX_ENDPOINT and NETBOX_TOKEN). On the switch the QoS policy-map is written first, then the LAGs (type lag, Port-channelN, as trunk or access port-channel), the LAG members, the access ports and the trunk ports.

Ports without a NetBox mode and without a LAG are left alone, except disabled ones, which are shut down. Management and stack ports and virtual interfaces are ignored.

Port-channels are never removed; the playbook netbox2remove_channel.yaml does that.

## Parameters

| Name | Type | Required | Default | Description |
| --- | --- | --- | --- | --- |
| `interfaces2switch_device` | str | yes |  | Name of the NetBox device whose interfaces are written. |
| `interfaces2switch_member_mode` | str | no | `active` | LACP mode written for all LAG members. |
| `interfaces2switch_ignored_types` | list | no | `['lag', 'virtual']` | NetBox interface types that are not written as physical ports. |
| `interfaces2switch_max_age_seconds` | int | no | `None` | Only interfaces changed in the last N seconds are read from NetBox; null or 0 reads all. |

## Example

```yaml
- ansible.builtin.include_role:
    name: kiksen.netbox.interfaces2switch
  vars:
    interfaces2switch_device: <value>
```

The full specification is in `meta/argument_specs.yml` (`ansible-doc -t role kiksen.netbox.interfaces2switch`).
