# Changelog

## 0.1.0

- First release as the collection `kiksen.netbox`, split from `ansible-collection-netconf`.
- Roles `interfaces2switch` and `vlgroup2switch`.
- `interfaces2switch` and `netbox2remove_channel.yaml` read all interfaces of a virtual chassis (`virtual_chassis_id`), not only those of one member. The roles fail if a member returns no interface or names are not unique.
- The Python inventory script was replaced by `inventory/netbox_nb_inventory.yml` (plugin `netbox.netbox.nb_inventory`).
