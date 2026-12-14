# image_test_vm

Boots the composed image as a temporary VM and adds it to the in-memory inventory.
Used by [`image_build.yml`](../../image_build.yml).

## Requirements

KVM on the build host, and `image_compose` run first. `image_work_dir` must be set in inventory.

## Variables

Inputs and their defaults are explained in [`defaults/main.yml`](defaults/main.yml);
types and allowed values are in [`meta/argument_specs.yml`](meta/argument_specs.yml).

Facts set for later tasks: A host in the group `image_test_vm_group`, carrying the connection details and `image_build_host`.

Other entry points (`tasks_from`): `stop` keeps the sealed disk and undefines the VM; `cleanup` removes both. If you change `image_test_vm_group`, also change `hosts:` in `image_build.yml`.

## Example

```yaml
- hosts: image_builder
  become: true
  roles:
    - role: image_compose
    - role: image_test_vm
```

## Behaviour

- **Idempotent:** No. Every run creates a new VM.
- **Atomic:** No.
- **Rollback:** `image_cleanup.yml` removes the VM and its disk.

## License

MIT
