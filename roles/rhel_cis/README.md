# rhel_cis

Applies the CIS benchmark controls for the selected level and profile, or audits them with goss.
Used by [`site.yml`](../../site.yml).

## Requirements

Facts gathered and root privileges. Changes are refused until `cis_accept_risk` is true.

## Variables

Inputs and their defaults are explained in [`defaults/main.yml`](defaults/main.yml);
types and allowed values are in [`meta/argument_specs.yml`](meta/argument_specs.yml).

Facts set for later tasks: None. Findings and reboot reasons are printed at the end of the run.

Tags: `rhel_cis_section1` to `rhel_cis_section7` select one benchmark section; `rhel_cis_audit` marks the audit, which runs whenever `cis_run_audit` is true.

## Example

```yaml
- hosts: cis_hardening
  become: true
  roles:
    - role: rhel_cis
      vars:
        cis_level: 1
        cis_profile: server
        cis_accept_risk: true
```

## Behaviour

- **Idempotent:** Yes
- **Atomic:** No.
- **Rollback:** No automatic rollback. See "Rolling back" in the [project README](../../README.md#rolling-back).

## License

MIT
