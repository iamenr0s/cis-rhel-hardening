Example group variables. `cis_l1_servers` needs no file because it uses the
defaults in `cis_hardening.yml`. Variables in a more specific group such as
`cis_l2_servers` take precedence over `cis_hardening`.

You do not need per-OS group_vars: the role reads the host's major version
(8, 9 or 10) and picks the matching benchmark and platform details itself.
`el8.yml` only sets the Python interpreter. Add `el9.yml` / `el10.yml` only if
you want different settings per OS version.
