# Contributing

Thanks for taking the time to contribute to `cis-rhel-hardening`!

## Getting started

1. Fork the repository and create your branch from `main`.
2. Install the development dependencies:

   ```bash
   pip install -r requirements-lint.txt -r requirements-molecule.txt
   ansible-galaxy collection install -r requirements.yml
   ```

   EL8 hosts need `ansible-core` 2.16 and `requirements-el8.yml`; see
   [Mixed fleets](README.md#mixed-fleets-el8-with-el9el10).

## Making changes

- Keep changes small and focused — one topic per pull request.
- Follow the existing YAML style; lint rules live in `.yamllint` and `.ansible-lint`.
- Name tasks after the CIS control they implement (RHEL 9 v2.0.0 numbering).
- If you add or change a variable, set a default in `roles/rhel_cis/defaults/main.yml`,
  describe it in `roles/rhel_cis/meta/argument_specs.yml`, and add a goss check in
  `roles/rhel_cis/templates/goss/`.
- If the change can break something on a host, add it to
  [Disruptive changes](README.md#disruptive-changes).

## Testing

Before opening a pull request, make sure lint and Molecule pass:

```bash
yamllint --strict .
ansible-lint

# Full test against the default distro (almalinux9)
cd roles/rhel_cis
molecule test

# Or against a specific distro
MOLECULE_DISTRO=almalinux10 molecule test
```

Molecule boots each distro in a KVM virtual machine, so it needs an x86_64 host with
KVM and libvirt (see [Testing](roles/rhel_cis/README.md#testing)). The CI matrix
covers AlmaLinux 8, 9 and 10, and each run must keep an OpenSCAP score of at least 95.

## Submitting a pull request

1. Ensure lint and tests pass locally.
2. Fill in the pull request template.
3. A maintainer will review your PR; CI must be green before merge.

## Reporting bugs and requesting features

Use the issue templates — they ask for the details (OS version, Ansible version, CIS level, role variables) needed to reproduce a problem.

## Code of Conduct

This project follows the [Contributor Covenant Code of Conduct](CODE_OF_CONDUCT.md). By participating you agree to abide by it.
