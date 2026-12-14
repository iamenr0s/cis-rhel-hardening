# image_publish

Converts the sealed image, writes checksums and optionally creates an oVirt template.
Used by [`image_build.yml`](../../image_build.yml).

## Requirements

The sealed disk and facts left by `image_compose` and `image_test_vm`. `image_work_dir` must be set in inventory. oVirt publishing also needs the `ovirt.ovirt` collection; keep `image_ovirt_password` in Ansible Vault.

## Variables

Inputs and their defaults are explained in [`defaults/main.yml`](defaults/main.yml);
types and allowed values are in [`meta/argument_specs.yml`](meta/argument_specs.yml).

Facts set for later tasks: `image_outputs`, `image_ovirt_template` and `image_ovirt_template_id`.

## Example

```yaml
- hosts: image_builder
  become: true
  tasks:
    - name: Convert and publish the image
      ansible.builtin.include_role:
        name: image_publish
```

## Behaviour

- **Idempotent:** No. Images are converted again on every run.
- **Atomic:** No.
- **Rollback:** Delete `image_output_dir` and, for oVirt, the template and its disk.

## License

MIT
