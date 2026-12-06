# 🪄 Curse Auto-Updater

**Update all your World of Warcraft addons in CurseForge with a single click — no menus, no clicking through each addon.**

It opens CurseForge for you (if it isn't already open), finds the **Update all** button, and clicks it. That's it.

---

## ⚡ TL;DR

```powershell
uv run update.py
```

CurseForge opens (if needed) and all your addons update. Done.

Want a desktop icon instead of typing? See **[Easy mode](#-easy-mode-no-typing)** below.

---

## 📥 No-install option: just download the .exe

Don't want to install anything? Grab the prebuilt program:

1. Go to the **[Releases](../../releases/latest)** page and download
   **`curse-update.exe`**.
2. Double-click it. It opens CurseForge (if needed) and updates all your addons.

> **Windows SmartScreen** may warn because the file isn't code-signed. Click
> **More info → Run anyway**. (It's the exact file built by this repo's
> [CI](../../actions) — you can rebuild it yourself; see *Build it yourself* below.)

Everything below is for running from source with `uv` instead.

---

## 📋 What you need first

1. **CurseForge** (the desktop app) installed — the normal one from
   [curseforge.com](https://www.curseforge.com/download/app).
2. **uv** — a small, free tool that runs this for you.
   Install it by pasting this into **PowerShell** and pressing Enter:

   ```powershell
   powershell -ExecutionPolicy Bypass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```

That's all. You do **not** need to install Python yourself — uv handles it.

---

## 🖱️ Easy mode (no typing)

Set this up once and you'll get a desktop icon you can double-click forever after.

1. Open PowerShell **in this folder** (Shift + right-click the folder → *Open PowerShell window here*).
2. Run these two lines once:

   ```powershell
   uv sync
   powershell -ExecutionPolicy Bypass -File .\create-shortcut.ps1
   ```

3. You now have an **"Update WoW Addons"** icon on your Desktop. 🎉
   - **Double-click it** any time you want to update your addons.
   - Right-click it → *Pin to taskbar* or *Pin to Start* to keep it handy.

(The icon just runs `update-addons.cmd`, which you can also double-click directly.)

---

## 💻 For the command line

Any of these, run from this folder:

```powershell
uv run update.py                 # open CurseForge if needed, then "Update all"
uv run update.py --each          # click each addon's own "Update" button instead
uv run update.py --list          # show every button the app has (for troubleshooting)
uv run update.py --name "Sync"   # click some other button by its exact name
```

### Already have `uv`? Run it without cloning, using `uvx`

`uvx` runs tools on the fly. Point it at this project and it builds + runs in one step:

```powershell
# From inside this folder:
uvx --from . curse-update

# Or straight from the repo (replace with your real URL once it's pushed):
uvx --from git+https://github.com/<you>/curse-auto-updater curse-update
```

`curse-update` accepts the same options as `update.py` above
(`--each`, `--list`, `--name`, `--no-relaunch`, `--exe`, `--timeout`).

---

## 🤔 How it works (the short version)

CurseForge is built on Electron, and its "remote debugging" port only exposes
its *ad frames* — not the real app window with the Update button. So instead of
a browser-automation approach, this tool uses **Windows UI Automation** (the
same accessibility layer screen readers use) to find and click the button.

Windows only builds that button list when the app starts with a special flag
(`--force-renderer-accessibility`). **You don't have to worry about this** — the
script adds the flag for you:

- If CurseForge is already open the right way → it just clicks.
- If it's open the normal way → it quietly restarts it with the flag.
- If it's closed → it opens it with the flag.

---

## 🛠️ Troubleshooting

| Problem | Fix |
|---|---|
| "Could not find CurseForge.exe" | Pass the path: `uv run update.py --exe "C:\path\to\CurseForge.exe"` |
| "did not become ready in time" | It may just be slow to load. Try again, or add `--timeout 90`. |
| Nothing seems to update | Run `uv run update.py --list` — if you see `Update all`, your addons may already be up to date. |
| It keeps restarting CurseForge | You had it open without the flag. That's normal the first time; it stays correct after. Use `--no-relaunch` to never let it restart the app. |

---

## 🧰 Build it yourself

Produce the standalone `curse-update.exe` locally:

```powershell
uv sync
uv run pyinstaller --onefile --name curse-update --collect-all comtypes update.py
# -> dist\curse-update.exe
```

CI does exactly this on every push (artifact on the **Actions** tab), and
pushing a tag like `v1.0.0` builds it and attaches it to a GitHub Release:

```powershell
git tag v1.0.0
git push origin v1.0.0
```

---

## 📁 What's in here

| File | What it does |
|---|---|
| `update.py` | The updater. |
| `update-addons.cmd` | Double-click this to run it (no terminal needed). |
| `create-shortcut.ps1` | Run once to make the Desktop shortcut. |
| `pyproject.toml` | Project + dependency info for uv. |
