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

[Molecule](molecule/default) boots the AlmaLinux cloud image in a KVM virtual machine,
set up with cloud-init and the separate partitions CIS asks for, then:

1. does a dry run, applies every Level 2 control and reboots
2. runs the role again to prove nothing changes
3. requires every goss check to pass
4. checks that services, DNS, HTTPS and package installs still work
5. prints the OpenSCAP score and the failed rules, and fails if the score is below 95
6. deletes the VM, also when a step failed

It needs an x86_64 host with KVM, `libvirt` with its `default` network and storage pool,
`virt-install`, `xorriso`, membership of the `libvirt` group and 2 GB of memory per VM.
CI runs the same command on GitHub's runners. The
[score history](https://github.com/iamenr0s/cis-rhel-hardening/tree/cis-scores) is updated
after each run on `main`, and every run keeps the OpenSCAP HTML reports as artifacts. Set
`CIS_SCAN_REPORT_DIR` to keep the reports of a local run.

```bash
pip install -r ../../requirements-molecule.txt    # plus the role's collections
MOLECULE_DISTRO=almalinux10 molecule test         # or almalinux9 (default), almalinux8
```

EL8 needs `ansible-core` 2.16. Images are kept in `~/.cache/rhel-cis-molecule`.

## License

MIT
