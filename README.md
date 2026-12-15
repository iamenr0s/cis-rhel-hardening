# CIS score history

OpenSCAP score (0-100) of the CIS Level 2 Server profile after each CI run on `main`.
Generated from [scores.json](scores.json); do not edit. The full HTML reports are
artifacts of each run, until GitHub deletes them.

| Date | almalinux8 | almalinux9 | almalinux10 | Commit | Run |
|---|---|---|---|---|---|
| 2026-12-15 | 98.09 | 96.02 | 95.10 | [6a5d4db](https://github.com/iamenr0s/cis-rhel-hardening/commit/6a5d4db95b01338c06711c288a57abaee26e1096) | [report](https://github.com/iamenr0s/cis-rhel-hardening/actions/runs/49663953624) |

## Rules that fail in the latest run

### AlmaLinux 8.10

- medium: Ensure Active Authselect Profile Includes PAM Modules
- medium: Ensure PAM password complexity module is enabled in system-auth
- medium: Configure Periodic Execution of AIDE
- medium: Ensure journald ForwardToSyslog is disabled
- medium: Install systemd-journal-remote Package
- medium: Ensure /var/tmp Located On Separate Partition
- medium: Set SSH Client Alive Count Max
- medium: Ensure Users Re-Authenticate for Privilege Escalation - sudo NOPASSWD
- low: Ensure overlayfs kernel module is not available
- low: Ensure /home Located On Separate Partition
- low: Ensure /tmp Located On Separate Partition
- low: Ensure /var Located On Separate Partition
- low: Ensure /var/log Located On Separate Partition
- low: Ensure /var/log/audit Located On Separate Partition

### AlmaLinux 9.9

- medium: Ensure Active Authselect Profile Includes PAM Modules
- medium: Configure Periodic Execution of AIDE
- medium: Ensure journald and rsyslog Are Not Active Together
- medium: The Postfix package is installed
- medium: Install systemd-journal-remote Package
- medium: Ensure /var/tmp Located On Separate Partition
- medium: Set SSH Client Alive Count Max
- medium: Ensure Users Re-Authenticate for Privilege Escalation - sudo NOPASSWD
- low: Ensure /home Located On Separate Partition
- low: Ensure /tmp Located On Separate Partition
- low: Ensure /var Located On Separate Partition
- low: Ensure /var/log Located On Separate Partition
- low: Ensure /var/log/audit Located On Separate Partition

### AlmaLinux 10.3

- medium: Ensure Active Authselect Profile Includes PAM Modules
- medium: Configure Periodic Execution of AIDE
- medium: Ensure journald and rsyslog Are Not Active Together
- medium: Ensure journald ForwardToSyslog is disabled
- medium: The Postfix package is installed
- medium: Install systemd-journal-remote Package
- medium: Ensure /var/tmp Located On Separate Partition
- medium: Set SSH Client Alive Count Max
- medium: Ensure Users Re-Authenticate for Privilege Escalation - sudo NOPASSWD
- low: Ensure overlayfs kernel module is not available
- low: Install sequoia-sq Package
- low: Ensure /home Located On Separate Partition
- low: Ensure /tmp Located On Separate Partition
- low: Ensure /var Located On Separate Partition
- low: Ensure /var/log Located On Separate Partition
- low: Ensure /var/log/audit Located On Separate Partition
