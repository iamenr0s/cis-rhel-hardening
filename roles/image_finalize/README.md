# image_finalize

Generalises the hardened VM, deletes the build account and powers the VM off.
Used by [`image_build.yml`](../../image_build.yml).

## Requirements

Run only inside the temporary image VM: it wipes logs, SSH host keys and the build account.

## Variables

Inputs and their defaults are explained in [`defaults/main.yml`](defaults/main.yml);
types and allowed values are in [`meta/argument_specs.yml`](meta/argument_specs.yml).

Facts set for later tasks: `image_finalized` (bool).

## Example

```yaml
- hosts: cis_image_vm
  become: true
  tasks:
    - name: Seal and power off
      ansible.builtin.include_role:
        name: image_finalize
```

## Behaviour

- **Idempotent:** No. It runs once, as the last step.
- **Atomic:** No.
- **Rollback:** None. Rebuild the image.

## License

MIT
