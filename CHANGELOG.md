# Changelog

## Unreleased

- New role `kiksen.netbox.interface_facts` and filter `kiksen.netbox.interface_facts`: read the interfaces of a NetBox device and return them by kind (`access`, `trunk`, `member`, `channel`, `unconfigured`) with `tagged_vlans_string` (e.g. `1-5,10`) for trunks.
- Breaking: the role `interfaces2switch` is removed. Its logic is now the playbook `examples/netbox2netconf.yaml`, which calls `interface_facts` and the roles of `kiksen.netconf`. `examples/interface_facts.yaml` shows the facts.

## 0.1.0

- First release as the collection `kiksen.netbox`, split from `ansible-collection-netconf`.
- Roles `interfaces2switch` and `vlgroup2switch`.
- `interfaces2switch` and `netbox2remove_channel.yaml` read all interfaces of a virtual chassis (`virtual_chassis_id`), not only those of one member. The roles fail if a member returns no interface or names are not unique.
- The Python inventory script was replaced by `inventory/netbox_nb_inventory.yml` (plugin `netbox.netbox.nb_inventory`).
