---
name: Bug report
about: Report a problem with the role
title: ''
labels: bug
assignees: ''
---

## Describe the bug

A clear and concise description of what the bug is.

## To reproduce

Playbook command and any non-default variables:

```yaml
cis_level: 1
cis_profile: server
```

## Expected behavior

What you expected to happen.

## Actual behavior

What actually happened. Include the relevant Ansible output (run with `-v` if possible), the CIS control number, and the OpenSCAP rule if a scan reports it:

```
paste output here
```

## Environment

- Target OS and version (e.g. RHEL 9.6, AlmaLinux 10):
- Ansible version (`ansible --version`):
- Commit of this repository:

## Additional context

Anything else that might help (proxy, air-gapped mirror, Satellite, containers on the host, etc.).
