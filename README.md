# 🪄 Curse Auto-Updater

**Update all your World of Warcraft addons in CurseForge with a single click — no menus, no clicking through each addon one at a time.**

It opens CurseForge for you (if it isn't already open), finds the **Update all** button, and clicks it. That's it.

---

## ⭐ Easy mode — download and double-click

No Python, no installing tools, nothing to set up.

1. **[⬇️ Download `curse-update.exe` from the latest release](../../releases/latest)**
   (under **Assets**).
2. Save it somewhere you'll find it — your **Desktop** is perfect.
3. **Double-click it** whenever you want to update your addons. A small window
   opens, CurseForge launches if it isn't already running, all your addons
   update, and it tells you when it's done.

That's the whole thing. 🎉

> **First time you run it, Windows SmartScreen may warn** that it's from an
> "unknown publisher" (because the file isn't code-signed). Click
> **More info → Run anyway**. It's the exact file built automatically by this
> repo — you can see the build on the [Actions tab](../../actions), or build it
> yourself (see **Build it yourself** near the end of this README).

### Want it one click away forever?

- **Right-click `curse-update.exe` → Pin to taskbar** (or *Pin to Start*).
  Now it's always one click away — no need to go find the file again.
- Or right-click it → **Send to → Desktop (create shortcut)** and rename the
  shortcut to something like *Update WoW Addons*.

### You only need one other thing

The **CurseForge desktop app** itself, installed normally from
[curseforge.com](https://www.curseforge.com/download/app). The updater drives
that app — it doesn't replace it.

---

## 🛠️ Troubleshooting

| Problem | Fix |
|---|---|
| SmartScreen blocks it | Click **More info → Run anyway** (it's unsigned, not unsafe). |
| "Could not find CurseForge.exe" | Make sure the CurseForge app is installed. If it's in an unusual place, see the command-line `--exe` option below. |
| "did not become ready in time" | CurseForge was just slow to start. Run it again. |
| Nothing seems to update | Your addons may already be up to date — the window will say so. |
| The window closes too fast to read | It shouldn't when double-clicked (it waits for a key). If you run it from a terminal, that's expected. |

---

## 🤔 How it works (the short version)

CurseForge is built on Electron, and its "remote debugging" port only exposes
its *ad frames* — not the real app window with the Update button. So instead of
browser automation, this tool uses **Windows UI Automation** (the same
accessibility layer screen readers use) to find and click the button.

Windows only builds that button list when the app starts with a special flag
(`--force-renderer-accessibility`). **You don't have to worry about this** — the
program handles it for you:

- If CurseForge is already open the right way → it just clicks.
- If it's open the normal way → it quietly restarts it with the flag.
- If it's closed → it opens it with the flag first.

---

# 👩‍💻 Advanced: run from source

Everything below is **optional** and meant for developers. Regular users should
use the standalone **Easy mode** exe described at the top of this README.

## Setup

Install [uv](https://docs.astral.sh/uv/) (a fast Python tool manager — it also
fetches the right Python for you):

```powershell
powershell -ExecutionPolicy Bypass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Then, from this folder:

```powershell
uv sync
```

## Run

```powershell
uv run update.py                 # open CurseForge if needed, then "Update all"
uv run update.py --each          # click each addon's own "Update" button instead
uv run update.py --list          # show every button the app has (troubleshooting)
uv run update.py --name "Sync"   # click some other button by its exact name
uv run update.py --exe "C:\path\to\CurseForge.exe"   # if auto-detection fails
uv run update.py --no-relaunch   # never launch/restart CurseForge yourself
```

### Run without cloning, via `uvx`

```powershell
uvx --from git+https://github.com/TillmanBuildsTech/curse-auto-updater curse-update
```

`curse-update` takes the same options as `update.py`.

### A desktop shortcut for the source version

If you're running from source and want the same double-click convenience as the
exe, run once:

```powershell
powershell -ExecutionPolicy Bypass -File .\create-shortcut.ps1
```

This makes an **"Update WoW Addons"** desktop shortcut that runs
`update-addons.cmd` (which just calls `uv run update.py`).

## 🧰 Build it yourself

Produce the standalone `curse-update.exe`:

```powershell
uv sync
uv run pyinstaller --onefile --name curse-update --collect-all comtypes update.py
# -> dist\curse-update.exe
```

CI builds this on every push (artifact on the **Actions** tab). Pushing a
version tag builds it and attaches it to a GitHub Release automatically:

```powershell
git tag v1.0.0
git push origin v1.0.0
```

---

## 📁 What's in here

| File | What it does |
|---|---|
| `update.py` | The updater itself. |
| `update-addons.cmd` | Double-click helper for the **source** version (runs `uv run update.py`). |
| `create-shortcut.ps1` | Makes a desktop shortcut for the **source** version. |
| `pyproject.toml` | Project + dependency info for uv. |
| `.github/workflows/` | CI (build/test) and release (publish the exe) automation. |
