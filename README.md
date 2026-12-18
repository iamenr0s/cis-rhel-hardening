[![Molecule](https://github.com/iamenr0s/cis-rhel-hardening/actions/workflows/molecule.yml/badge.svg)](https://github.com/iamenr0s/cis-rhel-hardening/actions/workflows/molecule.yml) [![Lint](https://github.com/iamenr0s/cis-rhel-hardening/actions/workflows/lint.yml/badge.svg)](https://github.com/iamenr0s/cis-rhel-hardening/actions/workflows/lint.yml) [![License: MIT](https://img.shields.io/github/license/iamenr0s/cis-rhel-hardening)](LICENSE)

# CIS hardening for RHEL 8, 9 and 10 families (Ansible remediation role)

Ansible project that **changes** RHEL, AlmaLinux, Rocky Linux and CentOS
Stream hosts of major versions **8, 9 and 10** to follow the matching CIS
Benchmark, with an optional read-only audit using
[goss](https://github.com/goss-org/goss). One role (`rhel_cis`) handles all
three versions: it detects the host's major version and applies the right
benchmark and platform details automatically.

It also includes an **image pipeline** (`image_build.yml`). It builds a
CIS-hardened image with RHEL image builder, scores it with OpenSCAP, and
publishes it (for example as an oVirt template) only if it reaches your
minimum score. See
[Building a CIS image and scoring it](#building-a-cis-image-and-scoring-it).

| OS family | CIS Benchmark | Distributions | ansible-core on the control node |
|---|---|---|---|
| EL8 | CIS Red Hat Enterprise Linux 8 Benchmark **v4.0.0** | RHEL 8, AlmaLinux 8, Rocky Linux 8 | **2.16 only** (see [Mixed fleets](#mixed-fleets-el8-with-el9el10)) |
| EL9 | CIS Red Hat Enterprise Linux 9 Benchmark **v2.0.0** | RHEL 9, AlmaLinux 9, Rocky Linux 9, CentOS Stream 9 | 2.16 or newer |
| EL10 | CIS Red Hat Enterprise Linux 10 Benchmark **v1.0.1** | RHEL 10, AlmaLinux 10, Rocky Linux 10, CentOS Stream 10 | 2.16 or newer |

> [!WARNING]
> **This is a remediation role, not a scanner. It modifies the target
> systems.** It edits SSH, PAM, sudo, firewall, kernel, SELinux, crypto-policy,
> logging and audit settings, stops and masks services, removes packages,
> changes file permissions and can require reboots. Applied without testing,
> it **can lock you out, break applications and stop network traffic.**
>
> **Always**
> 1. Run it against **non-production** copies of your systems first (clone,
>    snapshot or test VM built from the same image).
> 2. Do a dry run with `--check --diff` and read the output.
> 3. Read the [Disruptive changes](#disruptive-changes) table and set the
>    toggles for your environment.
> 4. Have **console access** (hypervisor, iLO/iDRAC, cloud serial console) and
>    a snapshot or backup before running against anything important.
>
> The role refuses to make changes until you set `cis_accept_risk: true`.
> It is provided as is, without warranty. It is **not** a certified CIS
> implementation; validate results with your own tooling (for example
> CIS-CAT or OpenSCAP `xccdf_org.ssgproject.content_profile_cis*`).

---

## Contents

- [What it does](#what-it-does)
- [Differences between EL8, EL9 and EL10](#differences-between-el8-el9-and-el10)
- [Requirements](#requirements)
- [Mixed fleets (EL8 with EL9/EL10)](#mixed-fleets-el8-with-el9el10)
- [Quick start](#quick-start)
- [Choosing a profile](#choosing-a-profile)
- [Turning individual controls on or off](#turning-individual-controls-on-or-off)
- [Running only part of the benchmark](#running-only-part-of-the-benchmark)
- [Audit mode (goss)](#audit-mode-goss)
- [Disruptive changes](#disruptive-changes)
- [What is not automated](#what-is-not-automated)
- [Reboots](#reboots)
- [Rolling back](#rolling-back)
- [Building a CIS image and scoring it](#building-a-cis-image-and-scoring-it)
- [Scoring any host (scan.yml)](#scoring-any-host-scanyml)
- [Project layout](#project-layout)
- [References](#references)
- [Contributing](#contributing)
- [Security](#security)
- [License](#license)
- [Author Information](#author-information)

---

## What it does

The role `rhel_cis` covers all seven sections of the CIS RHEL benchmarks. The
RHEL 8 v4.0.0, RHEL 9 v2.0.0 and RHEL 10 v1.0.1 benchmarks share the same
seven-section layout:

| Section | Area | Examples of what changes |
|---|---|---|
| 1 | Initial setup | filesystem kernel modules, mount options, dnf gpgcheck, SELinux, bootloader, ASLR/ptrace/core dumps, crypto policy, banners, GDM |
| 2 | Services | masks/removes unneeded server services, removes insecure clients, chrony, cron/at |
| 3 | Network | wireless/bluetooth, uncommon protocol modules, network sysctls |
| 4 | Firewall | firewalld enabled, conflicting firewalls disabled, loopback rules |
| 5 | Access | sshd hardening, sudo, su restriction, PAM (faillock, pwquality, pwhistory), password aging, system accounts, shell timeout and umask |
| 6 | Logging & auditing | AIDE, journald/rsyslog, log file permissions, auditd + CIS audit rules (Level 2) |
| 7 | Maintenance | permissions on passwd/shadow/group files, shadowed passwords, empty passwords, home directories, dot files |

Where a control cannot be fixed safely in an automated way (for example
"/var is a separate partition" or "review SUID binaries"), the role records a
**finding** and prints it at the end of the run instead of guessing.

## Differences between EL8, EL9 and EL10

The controls, toggles and playbooks are the same for all three versions.
Platform differences are handled in `roles/rhel_cis/vars/main.yml`
(`cis_os_matrix`) and by read-only checks on each host at the start of a run:

| Area | EL8 | EL9 | EL10 |
|---|---|---|---|
| Benchmark | v4.0.0 | v2.0.0 | v1.0.1 |
| ansible-core | must be 2.16 (system Python 3.6) | 2.16+ | 2.16+ |
| `NO-SHA1` crypto sub-policy | without `sha1_in_certs` (not supported by EL8 crypto-policies) | full | full |
| `NO-SSHETM` sub-policy | applied if the installed crypto-policies supports `etm@SSH`, otherwise skipped and reported | same check | same check |
| Password history (`pwhistory.conf`) | needs pam-1.3.1-24.el8 or later; otherwise skipped and reported | supported | supported |
| `cis_password_hash` | SHA512 only | SHA512 only | SHA512 or YESCRYPT |
| 32-bit (`arch=b32`) audit rules | added on x86_64 if the kernel has IA32 emulation | same check | same check |
| `/etc/sysconfig/network-scripts` audit watch | yes | yes | no (directory removed) |
| auditd restart | `service auditd restart` | `service auditd restart` | `auditctl --signal reload` if `service` is not installed |
| `overlay` module (CIS RHEL 10 1.1.1.6) | disabled at Level 2 (breaks containers) | opt-in via `cis_disable_overlay` | disabled at Level 2 (breaks containers) |

**CIS numbering.** Task names and goss titles use the RHEL 9 v2.0.0 control
numbers. RHEL 8 v4.0.0 uses the same layout. RHEL 10 v1.0.1 is close, but some
numbers shift, and a few controls are new (for example `overlay`). The level
and profile assigned to each control follows the benchmarks as closely as
possible. Check them against your licensed copies before using the results
for a formal audit.

## Requirements

**Control node**

- `ansible-core` **2.16** if any target is EL8. For EL9/EL10-only fleets,
  2.16 or newer works (lints cleanly with `ansible-lint` on ansible-core 2.22,
  syntax-checked on 2.16).
- Collections: `ansible.posix` and `community.general`:

  ```bash
  # ansible-core 2.17+ (EL9/EL10)
  ansible-galaxy collection install -r requirements.yml
  # ansible-core 2.16 (needed for EL8) - pinned to versions that support 2.16
  ansible-galaxy collection install -r requirements-el8.yml
  ```

**Managed hosts**

- EL8, EL9 or EL10: RHEL, AlmaLinux, Rocky Linux or CentOS Stream
  (x86_64 or aarch64). Use a current minor release (8.10, 9.x, 10.x). Some
  controls need recent package updates (see the table above).
- Python 3: `/usr/libexec/platform-python` on EL8, `python3` on EL9/EL10. Both
  are present by default.
- SSH access as a **non-root user with sudo**. Root SSH login is disabled by
  the role, and it refuses to run if Ansible connects as root (see
  `cis_lockout_protection`).
- Working package repositories (dnf installs `aide`, `firewalld`, `chrony`
  and others).
- For the goss audit: outbound HTTPS to `github.com` **or** a goss binary you
  supply (`cis_goss_local_binary`) **or** goss already installed at
  `/usr/local/bin/goss`.

## Mixed fleets (EL8 with EL9/EL10)

ansible-core 2.17 and newer cannot run the `dnf` module on EL8, because the
dnf Python bindings only exist for EL8's system Python 3.6. The role checks
this and **stops on EL8 hosts if the control node runs ansible-core newer than
2.16**, rather than failing halfway through.

Options:

1. **Run everything with ansible-core 2.16.** It supports EL8, EL9 and EL10
   targets. Red Hat Ansible Automation Platform still ships ansible-core 2.16
   execution environments for RHEL 8 managed nodes.
2. **Two control environments:** ansible-core 2.16 for EL8, current
   ansible-core for EL9/EL10:

   ```bash
   # ansible-core 2.16 virtualenv for EL8
   python3 -m venv ~/venvs/ansible216
   ~/venvs/ansible216/bin/pip install "ansible-core>=2.16,<2.17"
   ~/venvs/ansible216/bin/ansible-galaxy collection install -r requirements-el8.yml
   ~/venvs/ansible216/bin/ansible-playbook site.yml --limit el8 --check --diff

   # current ansible-core for the rest
   ansible-playbook site.yml --limit 'el9:el10' --check --diff
   ```

The example inventory has `el8`, `el9` and `el10` groups for this.

## Quick start

```bash
# 1. Install collections (use requirements-el8.yml with ansible-core 2.16)
ansible-galaxy collection install -r requirements.yml

# 2. Inventory: put your TEST hosts in the cis_hardening group
cp inventory/hosts.ini.example inventory/hosts.ini
vi inventory/hosts.ini

# 3. Review and set your environment's values
vi group_vars/cis_hardening.yml              # profile, NTP, SSH allow-groups...
less roles/rhel_cis/defaults/main.yml       # every toggle, with warnings

# 4. Dry run - shows what WOULD change; nothing is modified
ansible-playbook site.yml --check --diff

# 5. Apply (test hosts only, until you are confident)
ansible-playbook site.yml -e cis_accept_risk=true

# 6. Audit afterwards (read-only)
ansible-playbook audit.yml
```

## Choosing a profile

Two variables select the CIS profile:

| Variable | Values | Meaning |
|---|---|---|
| `cis_level` | `1` (default), `2` | Level 2 includes everything in Level 1, plus stricter controls (auditd, uncommon network modules, SSH forwarding off...) |
| `cis_profile` | `server` (default), `workstation` | Some controls differ by profile, e.g. avahi/cups/autofs/usb-storage are Level 1 for servers but Level 2 for workstations |

That gives the four CIS profiles: **Level 1 Server**, **Level 2 Server**,
**Level 1 Workstation**, **Level 2 Workstation**.

**Examples**

```bash
# Level 1 Server (default)
ansible-playbook site.yml -e cis_accept_risk=true

# Level 2 Server
ansible-playbook site.yml -e cis_accept_risk=true -e cis_level=2

# Level 1 Workstation
ansible-playbook site.yml -e cis_accept_risk=true -e cis_profile=workstation

# Level 2 Workstation, only on hosts in the "desktops" group
ansible-playbook site.yml -e cis_accept_risk=true \
  -e cis_level=2 -e cis_profile=workstation -e cis_target_hosts=desktops

# Dry run of Level 2 Server against a single host
ansible-playbook site.yml --check --diff -e cis_level=2 --limit db01.example.com

# Level 1 Server on EL10 hosts only
ansible-playbook site.yml -e cis_accept_risk=true --limit el10

# Level 1 Server on EL8 hosts (ansible-core 2.16 environment)
~/venvs/ansible216/bin/ansible-playbook site.yml -e cis_accept_risk=true --limit el8
```

The benchmark (RHEL 8, 9 or 10) is never chosen by hand; each host gets the
one matching its major version. To use different settings per OS version,
add `group_vars/el8.yml`, `el9.yml` or `el10.yml`.

To keep the profile per group of hosts, use group_vars instead of `-e`
(examples are included):

```
group_vars/cis_hardening.yml     -> cis_level: 1, cis_profile: server (everyone)
group_vars/cis_l2_servers.yml    -> cis_level: 2
group_vars/cis_workstations.yml  -> cis_profile: workstation
```

## Turning individual controls on or off

All settings live in **`roles/rhel_cis/defaults/main.yml`**, grouped by CIS
section and commented with the CIS reference and any risks.

Each control defaults to a **profile expression**, for example:

```yaml
cis_disable_usb_storage: "{{ cis_l1_server_l2_ws }}"   # L1 Server / L2 Workstation
cis_auditd: "{{ cis_l2 }}"                              # Level 2 only
```

So choosing `cis_level`/`cis_profile` switches the right controls on. To
override one control regardless of profile, set it to a literal `true` or
`false` in group_vars, host_vars or with `-e`:

```yaml
# group_vars/k8s_nodes.yml - Kubernetes nodes need forwarding and their own firewall
cis_disable_ip_forwarding: false
cis_firewall: false
cis_unneeded_service_action: mask

# group_vars/web.yml - keep the web server running
cis_services_required: [web-server]
cis_firewall_allowed_services: [ssh, http, https]
```

You can also turn whole sections off:

```yaml
cis_section4_firewall: false
```

The profile helpers (`cis_l1`, `cis_l2`, `cis_l1_server`, `cis_l2_server`,
`cis_l1_server_l2_ws`) are computed in `vars/main.yml`. Don't set them;
change `cis_level` and `cis_profile` instead.

## Running only part of the benchmark

Each section is tagged `rhel_cis_section1` ... `rhel_cis_section7`:

```bash
# Only SSH/PAM/sudo/accounts (section 5), dry run first
ansible-playbook site.yml --tags rhel_cis_section5 --check --diff
ansible-playbook site.yml --tags rhel_cis_section5 -e cis_accept_risk=true

# Everything except the firewall
ansible-playbook site.yml --skip-tags rhel_cis_section4 -e cis_accept_risk=true
```

A good rollout order is to apply one section at a time on a test host and
check your applications after each one, starting with the lower-risk
sections (7, 1, 3), then 2, 6, 5 and 4.

## Audit mode (goss)

`audit.yml` runs the role with `cis_remediate: false` and
`cis_run_audit: true`. It:

1. Uses goss from `/usr/local/bin/goss`, or copies `cis_goss_local_binary`
   from the controller, or downloads goss **v0.4.9** from GitHub (checked
   against the published SHA-256).
2. Renders a gossfile **from the same toggles** used for remediation, so only
   the **enabled** controls for your profile are checked (about 95-115 checks).
3. Runs `goss validate`, prints a summary and the failed checks, and saves
   the JSON report on the controller in `reports/<host>-cis-goss-<time>.json`.

```bash
# Audit only (read-only)
ansible-playbook audit.yml
ansible-playbook audit.yml -e cis_level=2

# Remediate then audit in one run
ansible-playbook site.yml -e cis_accept_risk=true -e cis_run_audit=true

# Make the play fail if any check fails (useful in CI or image pipelines)
ansible-playbook audit.yml -e cis_audit_fail_on_findings=true

# Air-gapped: copy goss from the controller
ansible-playbook audit.yml -e cis_goss_local_binary=/opt/bin/goss-linux-amd64

# Do not install goss at all
ansible-playbook audit.yml -e cis_goss_install=false
```

**Without goss:** if goss is not available and
`cis_audit_fallback_check_mode` is `true` (the default), the audit re-runs the
remediation tasks in **forced check mode**. Every task reported as `changed`
in the play recap is a control that is not compliant. Nothing is modified.
The same works any time with:

```bash
ansible-playbook site.yml --check --diff
```

The audit is intentionally lightweight. It checks this role's settings and is
not a replacement for a full CIS scanner.

## Disruptive changes

Review these before the first run. Each one has a toggle in
`defaults/main.yml`.

| Control | Risk | Toggle(s) |
|---|---|---|
| **SSH `PermitRootLogin no`** | Anyone logging in directly as root (including Ansible) is locked out. The role aborts if Ansible itself connects as root. | `cis_ssh_permit_root_login`, `cis_lockout_protection` |
| **SSH AllowUsers/AllowGroups** | Users not listed cannot log in. The role aborts if your Ansible user would be excluded. | `cis_ssh_allow_*`, `cis_ssh_deny_*` |
| **SSH DisableForwarding (L2)** | Breaks port forwarding, X11, agent forwarding and jump-host workflows. | `cis_ssh_disable_forwarding` |
| **Crypto policy** `DEFAULT:NO-SHA1:NO-WEAKMAC:NO-SSHCBC:NO-SSHCHACHA20:NO-SSHETM:NO-SSHWEAKCIPHERS:NO-SSHWEAKMACS:NO-RPMSHA1` | Old SSH clients, SHA-1 signed certificates/repos and legacy TLS peers stop working. UMAC is off for SSH, and on RHEL 10 HMAC-SHA1 too. Full effect after reboot. | `cis_crypto_policy`, `cis_crypto_subpolicies` |
| **firewalld** | Enabled with only `ssh` open. Masks iptables-services and nftables.service. Breaks hosts relying on other ports or custom rules (Kubernetes/CNI, Docker, VPN). | `cis_firewall`, `cis_firewall_allowed_services`, `cis_firewall_allowed_ports` |
| **IP forwarding off** | Breaks routers, VPN gateways, container hosts and Kubernetes nodes. | `cis_disable_ip_forwarding` |
| **Strict rp_filter** | Can break asymmetric routing and multi-homed hosts. | `cis_sysctl_ipv4` |
| **Services masked or removed** | httpd, nginx, nfs-server, rpcbind, cups, avahi, samba, snmpd... are stopped. rpcbind is needed by NFSv3. `remove` mode may also remove dependent packages. | `cis_services_required`, `cis_unneeded_service_action` |
| **SELinux enforcing** | Applications without correct policy or labels fail. If SELinux was disabled, the role sets permissive plus a full relabel (long reboot); run it again later to enforce. | `cis_selinux`, `cis_selinux_state` |
| **PAM faillock** | 5 wrong passwords lock an account for 15 minutes. L2 also locks root (`even_deny_root`). | `cis_faillock_*` |
| **Password quality/history** | New passwords must be 14+ characters with 4 classes, and cannot reuse the last 24. | `cis_pwquality`, `cis_pwhistory_remember` |
| **Password aging on existing users** | Off by default. If enabled, users with old passwords must change them immediately, and service accounts with passwords may expire. | `cis_password_aging_existing_users` |
| **System accounts set to nologin and locked** | Service accounts that need a shell (`su - postgres`, application accounts) stop working. | `cis_system_accounts_shell_exceptions` |
| **su restricted to an empty group** | Nobody except root can use `su` until you add members. sudo is not affected. | `cis_restrict_su`, `cis_su_group_members` |
| **cron.allow / at.allow** | Only listed users (default: root) can create cron or at jobs. `cron.deny` and `at.deny` are deleted. | `cis_cron_allow_users`, `cis_at_allow_users` |
| **Shell timeout (TMOUT=900, read-only)** | Idle shells are logged out after 15 minutes, including tmux/screen panes. | `cis_shell_timeout`, `cis_shell_tmout` |
| **umask 027** | New files are not world-readable. Can break shared directories and some deployments. | `cis_default_umask` |
| **noexec on /tmp, /var/tmp, /dev/shm** | Breaks installers and applications that execute from temp directories. Filesystems are remounted immediately by default. | `cis_partitions`, `cis_partition_remount` |
| **overlay disabled (L2, RHEL 8 and 10)** | Breaks podman, docker, containerd, Kubernetes and toolbox. Set it to `false` on every host that runs containers. Off by default on RHEL 9. | `cis_disable_overlay` |
| **usb-storage, squashfs, udf disabled** | USB disks stop working. udf is needed for provisioning on some clouds (e.g. Azure). | `cis_disable_usb_storage`, `cis_fs_modules_l2` |
| **can, firewire-core, atm disabled (RHEL 8 and 10)** | CAN bus devices (vehicles, industrial equipment) and FireWire devices stop working. | `cis_disable_extra_modules`, `cis_extra_modules` |
| **Postfix installed (L2)** | auditd emails root when the audit disk fills up, which needs a mail server. Postfix only listens on the host itself. Turn it off if the host has another mail server. | `cis_mta_install`, `cis_mta_local_only` |
| **Custom authselect profile** | The host moves to `custom/cis-hardening`. Its files are links to the profile it used before, so PAM itself does not change. On RHEL 8 `system-auth` is a copy with one setting changed, so it no longer gets vendor updates. | `cis_authselect_custom_profile` |
| **auditd (L2)** `admin_space_left_action = single`, `disk_full_action = single` | When the audit partition fills, **the host drops to single-user mode**. `keep_logs` never deletes logs. Size and monitor `/var/log/audit`. | `cis_auditd_*` |
| **Immutable audit rules (L2)** | Audit rule changes need a reboot. | `cis_auditd_immutable` |
| **rsyslog stopped (RHEL 9 and 10)** | CIS wants one logging system, so journald replaces rsyslog. `/var/log/messages` and `/var/log/secure` are no longer written: use `journalctl`. Log agents that read those files, hand-written rsyslog forwarding and rsyslog log servers stop working. Hosts with `cis_rsyslog_remote_target` keep rsyslog. | `cis_logging_system: rsyslog` |
| **AIDE database build** | Heavy disk I/O for several minutes on the first run. | `cis_aide` |
| **No weak dependencies in dnf (L2, RHEL 8 and 10)** | Packages that are only recommended are no longer installed automatically. | `cis_dnf_disable_weak_deps` |
| **GDM removed (L2 Server)** | Removes the graphical login. | `cis_remove_gdm`, `cis_remove_xorg` |
| **Updates** | Off by default. If enabled, upgrades all packages. | `cis_apply_updates` |

**Not changed on purpose** (reported as findings instead): sudo rules with
`NOPASSWD` (removing them would break Ansible and other automation), repos
with `gpgcheck=0`, rsyslog configured to receive remote logs, `.forward` and
`.rhosts` files, and missing separate partitions.

## What is not automated

These are reported as findings or left to you:

- **Separate partitions** for /tmp, /var, /var/tmp, /var/log,
  /var/log/audit and /home (1.1.2.x). Plan these in your kickstart or image.
- **Bootloader password** (1.4.1) unless you supply `cis_grub_password_hash`
  (generate it with `grub2-mkpasswd-pbkdf2` and store it in Ansible Vault).
- **SSH access lists** (5.1.7) unless you set `cis_ssh_allow_*` or `cis_ssh_deny_*`.
- **Version-dependent skips** (reported as findings): `NO-SSHETM` when
  crypto-policies doesn't support `etm@SSH`, and password history when pam
  doesn't read `pwhistory.conf` (older EL8 pam). Update the packages and run
  the role again.
- **Sending the journal to a log server** (6.2.2.1.x) unless you set
  `cis_journal_upload_url`. Without it, OpenSCAP reports `systemd-journal-remote`
  as missing on RHEL 8 and 10.
- **repo_gpgcheck** (1.2.1.3) is off by default. Many third-party, mirror and
  Satellite content-view repositories do not sign metadata.
- Manual CIS controls: IPv6 status, approved services and open ports,
  unconfined SELinux services, remote logging design, logrotate, SUID/SGID
  review, root PATH integrity.
- **Report-only checks:** world-writable files, unowned files, duplicate UIDs,
  GIDs and names, extra UID/GID 0 accounts, root password state.

## Reboots

Some changes only take full effect after a reboot: kernel arguments
(`audit=1`, `audit_backlog_limit`), SELinux mode changes and relabels,
the crypto policy, and immutable audit rules. The role prints
`REBOOT REQUIRED: <reasons>` at the end. To let it reboot automatically:

```bash
ansible-playbook site.yml -e cis_accept_risk=true -e cis_allow_reboot=true
```

## Rolling back

There is **no automatic rollback**. Use VM snapshots or backups. Most changes
are in clearly named files you can remove:

- `/etc/ssh/sshd_config.d/00-cis-hardening.conf` (previous version kept as a
  timestamped backup). The role also sets `GSSAPIAuthentication` in
  `50-redhat.conf`, and on RHEL 8 repeats the settings in `sshd_config`
- `/etc/sudoers.d/00-cis-hardening`
- `/etc/modprobe.d/cis-*.conf`
- `/etc/sysctl.d/60-cis-*.conf`
- `/etc/security/pwquality.conf.d/50-cis.conf`
- `/etc/profile.d/50-cis-*.sh`
- `/etc/audit/rules.d/50-cis.rules`, `99-finalize.rules`
- `/etc/crypto-policies/policies/modules/NO-*.pmod`
  (then run `update-crypto-policies --set DEFAULT`)
- `/etc/cron.d/aidecheck`
- rsyslog: `systemctl enable --now rsyslog`
- `/etc/systemd/journal-upload.conf.d/60-cis.conf`
  (then run `systemctl disable --now systemd-journal-upload`)
- authselect features: `authselect disable-feature with-faillock` and similar
- authselect profile: `authselect select <your earlier profile> <its features>`
- masked services: `systemctl unmask <unit>`

## Building a CIS image and scoring it

`image_build.yml` builds a hardened VM image with **RHEL image builder**,
hardens it with the `rhel_cis` role, **scores it with OpenSCAP**, and only
publishes it if the score reaches your minimum. The main target is
**oVirt / RHV / OLVM**, and the same pipeline produces images for other
platforms.

```
 build host                           test VM (temporary, on the build host)          controller
 ──────────                           ─────────────────────────────────────           ──────────
 1 image_compose                      3 rhel_cis   harden (twice, with reboots)
   blueprint + CIS partitions  ──▶    4 cis_scan   OpenSCAP CIS score ── gate ──▶      reports/<build id>/
   composer-cli / image-builder       5 image_finalize  generalise, power off           build-report.md/.json
 2 image_test_vm  boot qcow2  ──▶                                                       cis-scan-report.html
 6 image_publish  convert, SHA256SUMS, upload to oVirt as a template  ◀── sealed disk
 7 image_report   build report, final pass/fail
```

The hardening is **the same role** you run on live servers, so images and
servers get identical settings. The score comes from Red Hat's
`scap-security-guide` CIS profiles, a separate implementation of the
benchmark, so the role isn't grading its own work.

### Build host requirements

- RHEL (or AlmaLinux/Rocky) **8, 9 or 10**, registered and with working repos.
  Image builder builds the **same distribution**, at the **same or an older
  major version** than the host. Use a RHEL 10 host to build RHEL 10, 9 and 8
  images. Building CentOS or Rocky images on a RHEL host is not supported.
- **KVM** for the test VM: `/dev/kvm` must exist. If the build host is itself
  an oVirt VM, enable nested virtualization for it.
- About 50 GiB free under `/var` (compose cache, images, output).
- The `image_builder` inventory group, kept **outside** `cis_hardening`, so
  you don't harden your build host by accident.
- If the host gets content only from **Satellite** (no direct Red Hat CDN
  access), point image builder at your Satellite repositories with repository
  overrides in `/etc/osbuild-composer/repositories/` (see Red Hat's
  "Composing a customized RHEL system image" guide).
- To publish to oVirt: `python3-ovirt-engine-sdk4` on the build host (from
  the oVirt repositories), network access to the engine API and its imageio
  proxy (port 54323), and the `ovirt.ovirt` collection on the controller.

Everything runs as the playbook's normal SSH user with sudo. The controller
reaches the test VM through the build host (SSH ProxyJump), with a throwaway
key and a temporary `cisbuild` account. Both are deleted before the image is
sealed.

### Quick start

```bash
ansible-galaxy collection install -r requirements.yml   # includes ovirt.ovirt
cp inventory/hosts.ini.example inventory/hosts.ini       # set [image_builder]
vi group_vars/image_builder.yml                           # name, target, score gate, oVirt
ansible-vault create vault.yml                            # vault_image_ovirt_password: ...

ansible-playbook image_build.yml --limit builder01.example.com -e @vault.yml --ask-vault-pass
```

A run takes roughly 20 to 45 minutes: compose 10-20, hardening with reboots
5-15, scan 3-10, conversion and upload 2-10. The run ends with a summary
like this (example values):

```
Build    : el9-cis-1.0.0-20261214t131500 (ovirt, RedHat 9.6)
Score    : 93.4 (minimum 80) - PASS
Outputs  : ['/var/lib/cis-image-build/output/el9-cis-1.0.0-20261214t131500/el9-cis-1.0.0-20261214t131500.qcow2']
oVirt    : el9-cis-1.0.0
Report   : reports/el9-cis-1.0.0-20261214t131500/build-report.md
```

`build-report.md` has the score, the pass/fail counts, the failed rules
(highest severity first), the output files and the oVirt template. The full
OpenSCAP HTML report is next to it. The image itself records its build id
and score in `/etc/cis-image-release`.

### Image types (target profiles)

Every build is composed as **qcow2**, so it can be booted, hardened and scored
in the test VM. It is then converted to the format of the target. Pick the
target with `image_target`:

| `image_target` | Extra packages | Output | Published to |
|---|---|---|---|
| `ovirt` (default) | qemu-guest-agent, cloud-init | qcow2 | oVirt template |
| `kvm` | qemu-guest-agent, cloud-init | qcow2 | - |
| `openstack` | qemu-guest-agent, cloud-init | qcow2, raw | - |
| `vmware` | open-vm-tools, cloud-init | vmdk (streamOptimized) | - |
| `hyperv` | hyperv-daemons, cloud-init | vhdx | - |
| `raw` | cloud-init | raw | - |

```bash
# A VMware image from the same pipeline
ansible-playbook image_build.yml --limit builder01 -e image_target=vmware

# Several formats at once
ansible-playbook image_build.yml --limit builder01 -e '{"image_output_formats": ["qcow2","vmdk","raw"]}'

# A RHEL 8 image from a RHEL 9/10 build host (controller on ansible-core 2.16, see Mixed fleets)
~/venvs/ansible216/bin/ansible-playbook image_build.yml --limit builder01 \
  -e image_distro=rhel-8.10 -e image_name=el8-cis
```

To add a platform, add an entry to `image_target_profiles` in
`group_vars/image_builder.yml` with its packages, services, `output_formats`
and `publish`. Output formats available: `qcow2`, `raw`, `vmdk`, `vhdx`,
`vhd`. Publishing is implemented for oVirt. Other platforms get files plus
checksums on the build host.

> Public-cloud images (AWS, Azure, GCP) need platform agents and settings
> beyond a converted disk. Image builder has native types for those (`ami`,
> `vhd`, `gce`). They can't use this boot-harden-score flow as is; use the
> `kvm` target as a starting point if you need them.

### The score and the gate

- **What is scored:** the OpenSCAP CIS profile that matches the hardening
  profile: `cis_server_l1`, `cis` (Level 2 Server), `cis_workstation_l1` or
  `cis_workstation_l2`. It uses the `scap-security-guide` data stream for the
  image's distribution and major version.
- **The score** is OpenSCAP's default XCCDF score (0-100, weighted). The
  report also shows the simple pass rate (pass ÷ evaluated rules).
- **The gate:** `image_min_score` (default **80**). Below it, the VM is
  destroyed, nothing is converted or published, the report is still written,
  and the run fails. Raise it once you know your baseline.
- **Expect some failures:** rules this project deliberately leaves to you
  show up as failed until you configure them. Examples: bootloader password,
  remote logging, SSH Allow/Deny lists, NOPASSWD sudo rules. Set them in
  `image_cis_vars` or accept them in an OpenSCAP tailoring file
  (`cis_scan_tailoring_file`).
- `image_openscap_remediation: true` also lets image builder apply the
  OpenSCAP CIS remediation at build time. It's off by default so that one
  engine (the role) owns the settings.

### Tuning the hardening for images

Any `rhel_cis` variable can be set for images in `image_cis_vars`
(`group_vars/image_builder.yml`), for example the level, NTP servers or a
GRUB password hash. AIDE is initialised during the build (so the scan
passes) and then rebuilt on each new VM's first boot by
`aide-firstboot-init.service`. The CIS partitions come from the blueprint
(`image_filesystems`), so the partition rules that the role can only report
on live servers pass in images.

### If a build is interrupted

```bash
virsh -c qemu:///system list --all             # on the build host: find cisbuild-<build id>
ansible-playbook image_cleanup.yml --limit builder01 -e image_test_vm_name=cisbuild-<build id>
```

If a compose fails, its logs are saved in
`/var/lib/cis-image-build/<build id>/` on the build host.

## Scoring any host (scan.yml)

The same scanner works on existing servers. It only installs
`openscap-scanner` and `scap-security-guide`:

```bash
ansible-playbook scan.yml                      # profile from cis_level / cis_profile
ansible-playbook scan.yml -e cis_level=2 --limit el9
ansible-playbook scan.yml -e cis_scan_min_score=90 -e cis_scan_fail_below=true
```

Reports go to `reports/<host>/` (`cis-scan-summary.json` and
`cis-scan-report.html`). Running `site.yml` and then `scan.yml` gives you a
before/after comparison for a fleet.

## Project layout

```
.
├── ansible.cfg
├── requirements.yml               # collections for ansible-core 2.17+
├── requirements-el8.yml           # collections pinned for ansible-core 2.16 (EL8)
├── requirements-lint.txt          # linter versions used in CI
├── requirements-molecule.txt      # Molecule version used in CI
├── site.yml                       # remediation playbook (live hosts)
├── audit.yml                      # read-only goss audit playbook
├── scan.yml                       # OpenSCAP CIS score for any host
├── image_build.yml                # build + harden + score + publish an image
├── image_cleanup.yml              # remove a leftover test VM
├── inventory/hosts.ini.example    # el8/el9/el10, profile and image_builder groups
├── LICENSE
├── group_vars/                    # example per-group profiles, image_builder.yml
├── reports/                       # audit/scan/build reports and ansible.log
├── roles/image_compose/           # blueprint (CIS partitions) + compose, target profiles
├── roles/image_test_vm/           # temporary libvirt VM on the build host
├── roles/cis_scan/                # OpenSCAP scan, score, gate, reports
├── roles/image_finalize/          # generalise and power off the image VM
├── roles/image_publish/           # convert formats, checksums, oVirt template
├── roles/image_report/            # build report (Markdown, JSON), final pass/fail
└── roles/rhel_cis/                # every role also has README.md and meta/argument_specs.yml
    ├── defaults/main.yml          # ALL toggles - start here
    ├── vars/main.yml              # profile helpers, EL8/9/10 matrix, crypto modules
    ├── handlers/main.yml
    ├── templates/                 # sshd drop-in, audit rules, dconf, goss/section<N> checks
    ├── molecule/default/          # KVM VM test: converge, reboot, idempotence, goss audit, OpenSCAP score
    └── tasks/
        ├── main.yml
        ├── prelim.yml             # OS/version checks, safety gate, lockout protection, host probes
        ├── section1_initial_setup.yml
        ├── section2_services.yml
        ├── section3_network.yml
        ├── section4_firewall.yml
        ├── section5_access.yml
        ├── section6_logging.yml
        ├── section7_maintenance.yml
        ├── audit.yml              # goss install/render/run + fallback
        └── post.yml               # findings, reboot handling
```

## References

- CIS Red Hat Enterprise Linux 8 v4.0.0, 9 v2.0.0 and 10 v1.0.1 Benchmarks -
  <https://www.cisecurity.org/benchmark/red_hat_linux> (free PDFs for
  non-commercial use; control numbers in this project follow RHEL 9 v2.0.0)
- goss documentation - <https://goss.readthedocs.io>
- RHEL image builder - Red Hat "Composing a customized RHEL system image"
  guide for RHEL 8, 9 and 10 (blueprints, distro selection, OpenSCAP
  integration)
- ovirt.ovirt collection - `ovirt_disk`, `ovirt_vm`, `ovirt_template` modules
- Red Hat SCAP Security Guide CIS profiles for RHEL 8/9/10 (useful as an
  independent check) - `dnf install scap-security-guide openscap-scanner`
- ansible-lockdown RHEL8-CIS / RHEL9-CIS - larger community roles covering
  the same benchmarks, if you need per-rule variables and their own audit
  content

## Contributing

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) for the
local pipeline commands and pull request checklist. This project follows the
[Contributor Covenant Code of Conduct](CODE_OF_CONDUCT.md).

## Security

See [SECURITY.md](SECURITY.md) — GitHub private vulnerability reporting, no
public issues for security bugs.

## License

This project is licensed under the [MIT License](LICENSE).

## Author Information

Author: iamenr0s
