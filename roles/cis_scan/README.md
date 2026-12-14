# cis_scan

Runs an OpenSCAP CIS evaluation and saves the score and report on the controller.
Used by [`scan.yml`](../../scan.yml).

## Requirements

Facts gathered and root privileges.

## Variables

Inputs and their defaults are explained in [`defaults/main.yml`](defaults/main.yml);
types and allowed values are in [`meta/argument_specs.yml`](meta/argument_specs.yml).

Facts set for later tasks: `cis_scan_result` (dict) and `cis_scan_passed` (bool).

## Example

```yaml
- hosts: cis_hardening
  become: true
  roles:
    - role: cis_scan
      vars:
        cis_scan_min_score: 80
        cis_scan_fail_below: true
```

## Behaviour

- **Idempotent:** Host configuration: yes. The saved report changes on every run because it is timestamped.
- **Atomic:** No.
- **Rollback:** Remove the packages in `cis_scan_packages` and the directory `cis_scan_workdir`.

## License

MIT
