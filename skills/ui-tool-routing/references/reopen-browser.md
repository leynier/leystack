# Reopen the paired browser

When browse cannot reach the user's real browser because it is closed or its extension went offline, open that browser yourself, wait for the extension to reconnect, and retry once. Do not stop to ask the user to open Chrome.

## 1. Detect

Signals: `browse status` shows `Extension: disconnected`; `browse status --json` has `extension.connected: false` with `extension.pairingState: "paired-offline"` or `"not-seen"`; or a command fails with "No browser is connected".

Reopen only for these states. `unpaired` or `refused`, an incompatible extension protocol, or a stale relay are setup problems: follow `extension.nextStep` from `browse status --json` instead. Chrome Sync removes and reinstalls the extension on every signed-in machine at once, and a reinstalled extension has lost its pairing: when the browser is open with the extension enabled but `paired-offline` persists, run `browse pair` for a new code, then `browse pair --revoke` the stale entry.

## 2. Find the paired profile

Open the profile that already has the extension, never a new one. Do not pass `--user-data-dir`, `--remote-debugging-port`, or other flags that change the profile.

`browse pair --list` names each paired browser (for example `Chrome on my-laptop`). If the paired browser is on another computer, it cannot be opened from here; report that instead. The browse extension's Chrome Web Store ID is `mfnicocicmmlkpjnaffgihfjhdgjkdjg`.

The profile directory (`Default`, `Profile 1`, ...) is the folder under the browser's user data directory whose `Preferences` or `Secure Preferences` contains the extension ID. If none matches, use `profile.last_used` from that user data directory's `Local State`. If that is also missing, use `Default`.

| Platform | User data directory |
| --- | --- |
| Linux | `~/.config/google-chrome`, `~/.config/chromium`, or `~/snap/chromium/common/chromium` |
| macOS | `~/Library/Application Support/Google/Chrome` |
| Windows | `%LOCALAPPDATA%\Google\Chrome\User Data` |

```bash
# Linux and macOS: print the profile directories that have the extension
ext=mfnicocicmmlkpjnaffgihfjhdgjkdjg
find ~/.config/google-chrome ~/.config/chromium ~/snap/chromium/common/chromium \
  "$HOME/Library/Application Support/Google/Chrome" -mindepth 2 -maxdepth 2 \
  \( -name Preferences -o -name 'Secure Preferences' \) -exec grep -l "$ext" {} + 2>/dev/null |
  sed 's#/[^/]*$##' | sort -u
```

```powershell
# Windows
$ext = 'mfnicocicmmlkpjnaffgihfjhdgjkdjg'
$root = "$env:LOCALAPPDATA\Google\Chrome\User Data"
Get-ChildItem "$root\*\Preferences", "$root\*\Secure Preferences" -ErrorAction SilentlyContinue |
  Select-String -List -SimpleMatch $ext | ForEach-Object { Split-Path -Leaf (Split-Path $_.Path) } | Sort-Object -Unique
```

## 3. Open it detached

Launch the browser that owns that user data directory, with only `--profile-directory`. If the browser is already running, this opens a window in that profile without restarting it.

```bash
# Linux (google-chrome for ~/.config/google-chrome; chromium for the Chromium directories)
setsid -f google-chrome --profile-directory="Default" >/dev/null 2>&1 </dev/null

# macOS
open -na "Google Chrome" --args --profile-directory="Default"
```

```powershell
# Windows
Start-Process chrome.exe -ArgumentList '--profile-directory="Default"'
```

On Linux the launch needs the user's desktop session. If neither `DISPLAY` nor `WAYLAND_DISPLAY` is set (for example over SSH), do not guess a display; report that the browser must be opened on that desktop.

## 4. Wait, then retry once

Poll for up to 30 seconds, then retry the original command once.

```bash
for _ in $(seq 15); do browse status | grep -q '^Extension: connected' && break; sleep 2; done
```

```powershell
# Windows
foreach ($i in 1..15) { if ((browse status) -match '^Extension: connected') { break }; Start-Sleep 2 }
```

## 5. Report only what is still missing

If it still does not connect, rerun `browse status --json` and tell the user the specific gap, with the profile you opened: the browser opened but the extension is disabled or removed in that profile, the profile is not paired (`browse pair` or `browse install`), the paired browser is on another computer, or there is no desktop session to open it in. Do not fall back to a generic "open Chrome".

## Afterwards

Leave the browser open even though you started it; it is the user's real browser. Clean up only what the task created: your browse sessions (`browse session reset` or `delete`) and the tabs you opened.
