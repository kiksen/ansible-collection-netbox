# kiksen.netbox

Ansible collection that reads data from NetBox and writes it to Cisco IOS-XE switches with the
roles of [`kiksen.netconf`](https://github.com/kiksen/ansible-collection-netconf).
NetBox is only read.

## Install

```bash
ansible-galaxy collection install -r requirements.yml   # kiksen.netconf (git) and netbox.netbox
```

The controller needs `pynetbox`, `ncclient` and `lxml`. Environment: `NETBOX_ENDPOINT`, `NETBOX_TOKEN` (read-only).

## Roles

| Role | Purpose |
| --- | --- |
| `kiksen.netbox.interfaces2switch` | Writes LAGs, LAG members, access and trunk ports of a NetBox device to the switch |
| `kiksen.netbox.vlgroup2switch` | Writes the active VLANs of a NetBox VLAN group to the switch (replaces the VLAN list) |

Parameters of every role are in its `meta/argument_specs.yml`.

## Examples

Playbooks are in `examples/`, the dynamic inventory script is `inventory/netbox_switch.py`
(both are not part of the built collection):

```bash
uv run ansible-playbook -i inventory/netbox_switch.py examples/netbox2netconf.yaml
```

## Development

```bash
uv sync
mkdir -p ~/.ansible/collections/ansible_collections/kiksen
ln -sfn "$PWD" ~/.ansible/collections/ansible_collections/kiksen/netbox
ln -sfn "$PWD/../ansible-collection-netconf" ~/.ansible/collections/ansible_collections/kiksen/netconf
uv run ruff check && uv run pytest && uv run ansible-lint
```
