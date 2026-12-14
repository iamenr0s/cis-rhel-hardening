# image_report

Writes the build report on the controller, prints the result and fails the run
if the image did not pass. Used by [`image_build.yml`](../../image_build.yml).

## Requirements

The facts set by the last play of `image_build.yml`, and those left by
`image_compose`, `image_test_vm` and `image_publish`.

## Variables

Inputs and their defaults are explained in [`defaults/main.yml`](defaults/main.yml);
types are in [`meta/argument_specs.yml`](meta/argument_specs.yml).

Output: `build-report.md` and `build-report.json` in `image_report_dir`. The
value of `cis_grub_password_hash` is never written to them.

## Example

```yaml
- hosts: image_builder
  tasks:
    - name: Report the result
      ansible.builtin.include_role:
        name: image_report
```

## Behaviour

- **Idempotent:** Yes, for the same build.
- **Atomic:** No.
- **Rollback:** Delete `image_report_dir`.

## License

MIT
