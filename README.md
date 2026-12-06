# kiksen.netbox

Ansible collection that reads data from NetBox and writes it to Cisco IOS-XE switches with the
roles of [`kiksen.netconf`](https://github.com/kiksen/ansible-collection-netconf).
NetBox is only read.

## Install

```bash
ansible-galaxy collection install -r requirements.yml   # kiksen.netconf (git) and netbox.netbox
```

The controller needs `pynetbox`, `ncclient` and `lxml`. Environment: `NETBOX_ENDPOINT` (used by the roles), `NETBOX_API` (same URL, used by the inventory plugin) and `NETBOX_TOKEN` (read-only).

## Roles

| Role | Purpose |
| --- | --- |
| `kiksen.netbox.interface_facts` | Reads the interfaces of a NetBox device and returns them by kind (access, trunk, member, channel, unconfigured), like `kiksen.netconf.port_facts` does for the switch |
| `kiksen.netbox.vlgroup2switch` | Writes the active VLANs of a NetBox VLAN group to the switch (replaces the VLAN list) |

`examples/netbox2netconf.yaml` writes the interfaces to the switch: it calls `interface_facts` and then the roles of `kiksen.netconf`.

A device in a NetBox virtual chassis (stack) is read with all members, so every port of the stack is written. Parameters of every role are in its `meta/argument_specs.yml`.

## Examples

Playbooks are in `examples/`, the NetBox inventory is `inventory/netbox_nb_inventory.yml` (plugin `netbox.netbox.nb_inventory`; set the device name in it)
(both are not part of the built collection):

```bash
uv run ansible-playbook -i inventory/netbox_nb_inventory.yml examples/netbox2netconf.yaml
```

## Development

```bash
uv sync
mkdir -p ~/.ansible/collections/ansible_collections/kiksen
ln -sfn "$PWD" ~/.ansible/collections/ansible_collections/kiksen/netbox
ln -sfn "$PWD/../ansible-collection-netconf" ~/.ansible/collections/ansible_collections/kiksen/netconf
uv run ruff check && uv run pytest && uv run ansible-lint
```

## Release and upload to Galaxy

A release is published to Galaxy by GitHub Actions (`.github/workflows/release.yml`) when a tag `vX.Y.Z` is pushed.
Normal pushes and pull requests only run the tests (`ci.yml`) and never upload.

Publish `kiksen.netconf` first: this collection needs it (`requirements.yml`). After that you can add `kiksen.netconf` to `dependencies` in `galaxy.yml` and replace the git entry in `requirements.yml`.

One-time setup:

1. Log in at <https://galaxy.ansible.com> with GitHub (the namespace `kiksen` is created automatically).
2. Create an API token there (*Collections -> API token*).
3. Add it to the GitHub repository as the secret `GALAXY_API_KEY`
   (*Settings -> Secrets and variables -> Actions -> New repository secret*).

For every release:

1. Raise `version` in `galaxy.yml` (semantic versioning) and describe the change in `CHANGELOG.md`.
2. Check locally: `uv run ruff check && uv run pytest && uv run ansible-lint`.
3. Optional: build the package and look at its content: `uv run ansible-galaxy collection build` and `tar tzf kiksen-netbox-0.1.0.tar.gz`.
4. Commit and push to `main`, wait until the `CI` workflow is green.
5. Tag and push the tag (the tag must match `version` in `galaxy.yml`, otherwise the release fails):

   ```bash
   git tag v0.1.0
   git push origin v0.1.0
   ```

6. Watch the run under *Actions -> Release*. On success the collection is on Galaxy and a GitHub release with the tarball exists.

Notes:

- A published version can not be overwritten. Fix an error with the next patch version.
- If the release run fails before the publish step, delete the tag (`git push --delete origin v0.1.0`, `git tag -d v0.1.0`), fix the problem and tag again.
- Manual upload without GitHub: `uv run ansible-galaxy collection publish kiksen-netbox-0.1.0.tar.gz --token <token>`.
