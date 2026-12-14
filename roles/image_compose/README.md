# image_compose

Builds a qcow2 with the CIS partition layout from a generated blueprint.
Used by [`image_build.yml`](../../image_build.yml).

## Requirements

A RHEL-family 8 or newer build host, facts gathered, root privileges.

## Variables

Inputs and their defaults are explained in [`defaults/main.yml`](defaults/main.yml);
types and allowed values are in [`meta/argument_specs.yml`](meta/argument_specs.yml).

Facts set for later tasks: `image_base_image`, plus the internal facts `_image_build_id`, `_image_profile` and `_image_backend` used by the later image roles.

## Example

```yaml
- hosts: image_builder
  become: true
  roles:
    - role: image_compose
      vars:
        image_target: kvm
```

## Behaviour

- **Idempotent:** No. Every run builds a new image.
- **Atomic:** No.
- **Rollback:** Delete the build directory under `image_work_dir`.

## License

MIT
