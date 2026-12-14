# Mobile Access (Blink → Mac)

Stack: **Tailscale** (network) → **mosh** (transport) → **tmux** (persistence) → **claude**.

Facts:
- Mac host: `dl-laptop` (`100.107.246.92`), user `langkilde`
- `mosh-server` path: `/opt/homebrew/bin/mosh-server`

## Mac (start a persistent session)
- `cd ~/project`
- `tn main` — start tmux session
- `claude --continue` — resume most recent (or `claude --resume` to pick)
- Detach: `Ctrl-b` then `d`

## Phone/iPad (Blink)
- Tailscale iOS app connected
- `mosh langkilde@dl-laptop -- tmux attach -t main`
- Detach: `Ctrl-b` then `d` (session keeps running on Mac)

## Blink host setup (one-time)
- Hosts → add `dl-laptop`, user `langkilde`, hostname `dl-laptop`
- Set MOSH server path: `/opt/homebrew/bin/mosh-server`
- Then just: `mosh dl-laptop`

## Firewall (one-time — required, or mosh times out)
macOS firewall + stealth mode silently drops mosh's UDP unless `mosh-server` is allowlisted.
Symptom: SSH works but mosh fails with `Socket error: Operation timed out`.
- `sudo /usr/libexec/ApplicationFirewall/socketfilterfw --add /opt/homebrew/bin/mosh-server`
- `sudo /usr/libexec/ApplicationFirewall/socketfilterfw --unblockapp /opt/homebrew/bin/mosh-server`
- Stealth mode can stay ON; allowlisting the app is enough.
- **Gotcha:** `/opt/homebrew/bin/mosh-server` is a symlink into the versioned Cellar dir, so
  `brew upgrade mosh` resets this — re-run both commands after upgrading mosh.
- Check state: `sudo /usr/libexec/ApplicationFirewall/socketfilterfw --listapps | grep -i mosh`

## tmux aliases (in zshrc)
- `tn <name>` new · `ta <name>` attach · `tl` list · `tk <name>` kill
- Aliases are Mac-side interactive-shell only — they do NOT exist in Blink or in
  `mosh ... -- <cmd>`. Use the full command there: `tmux attach -t main`.

## Troubleshooting timeouts (check top-down — stop at first failure)
`Socket error: Operation timed out` = silence, nothing answered. Work the layers:
1. **Phone Tailscale actually connected?** (most common cause — iOS drops the VPN silently.)
   Open the Tailscale iOS app → must say "Connected"; check iOS Settings → VPN → Status: Connected.
   Verify from the Mac: `tailscale status` — the iOS node must show **online**, not offline.
2. **Mac awake?** A sleeping Mac won't answer. Keep plugged in / `caffeinate -s`.
3. **Plain SSH works?** `ssh langkilde@100.107.246.92` — fails here = layer below mosh (Tailscale/sleep),
   not mosh itself.
4. **Firewall allows mosh-server?** See the Firewall section above (re-check after `brew upgrade mosh`).
5. **Tailscale ACLs** — SSH uses separate `ssh` rules, so SSH can work while UDP 60000–61000 is
   blocked by a tightened `acls` block. Default is allow-all; only a concern if you customized it.

Rule of thumb: **timeout = nobody answered (phone off-tailnet / asleep / silent-drop firewall);
connection refused = host reached but port closed.** Refused is more "found" than timeout.

## Notes
- mosh survives WiFi↔LTE roaming, sleep, IP changes; tmux survives reboots
- UDP 60000–61000 for mosh — already routed inside Tailscale, nothing to open
- Both `mosh` and `tmux` are in `install.sh`
