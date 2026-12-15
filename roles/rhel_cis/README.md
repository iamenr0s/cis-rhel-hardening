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

## Testing

[Molecule](molecule/default) does a dry run in a rootless Podman container, applies
Level 2, runs it again to prove nothing changes, then requires every goss check to pass.

```bash
pip install -r ../../requirements-molecule.txt    # plus the role's collections
MOLECULE_DISTRO=almalinux10 molecule test         # or almalinux9 (default), almalinux8
```

EL8 needs `ansible-core` 2.16. Controls that need their own kernel are switched off
in [`group_vars/all.yml`](molecule/default/inventory/group_vars/all.yml) and are not
tested: SELinux, auditd, kernel modules, kernel-wide sysctls and mount options.

The [`kvm`](molecule/kvm) scenario covers those too. It applies every Level 2 control
to a real VM, reboots it, checks that a second run changes nothing, requires every goss
check to pass and prints the OpenSCAP score. It needs Vagrant with `vagrant-libvirt`
and about 2 GB of memory per VM, and is not run in CI:

```bash
MOLECULE_DISTRO=almalinux10 molecule test -s kvm  # add --parallel to overlap runs
```

## License

MIT
