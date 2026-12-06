r"""Auto-updater for the CurseForge desktop app.

CurseForge is an Overwolf `ow-electron` app. Its remote-debugging port
(``--remote-debugging-port``) exposes ONLY the third-party Overwolf ad
webviews, never the first-party app window that holds the "Update all"
button -- so Playwright/CDP cannot reach it. Instead we drive the app
through Windows UI Automation (the accessibility layer), which works
reliably as long as the app is launched with renderer accessibility on.

Launch CurseForge with accessibility enabled (PowerShell):

    Stop-Process -Name CurseForge -Force -ErrorAction SilentlyContinue
    Start-Process "$env:LOCALAPPDATA\Programs\CurseForge Windows\CurseForge.exe" `
        -ArgumentList '--force-renderer-accessibility'

Then run:

    uv run update.py --list     # list every button the app exposes
    uv run update.py            # click "Update all"
    uv run update.py --name "Update all"   # click a button by exact name
"""

import argparse
import os
import subprocess
import sys
import time

import uiautomation as auto

WINDOW_NAME_CONTAINS = "CurseForge"
WINDOW_CLASS = "Chrome_WidgetWin_1"
DEFAULT_BUTTON = "Update all"
ACCESSIBILITY_FLAG = "--force-renderer-accessibility"
EXE_DEFAULT = os.path.expandvars(
    r"%LOCALAPPDATA%\Programs\CurseForge Windows\CurseForge.exe"
)


def _double_clicked() -> bool:
    """True if this console was launched by double-click (not from a shell).

    When Explorer starts a console exe, this process is the only one attached to
    the console; from a terminal there are 2+ (the shell too).
    """
    try:
        import ctypes

        buf = (ctypes.c_uint * 1)()
        count = ctypes.windll.kernel32.GetConsoleProcessList(buf, 1)
        return count <= 1
    except Exception:
        return False


def find_exe(override: str | None = None) -> str | None:
    """Locate CurseForge.exe. Returns a path, or None if not found."""
    candidates = [override] if override else []
    candidates += [
        EXE_DEFAULT,
        os.path.expandvars(r"%PROGRAMFILES%\CurseForge Windows\CurseForge.exe"),
        os.path.expandvars(
            r"%LOCALAPPDATA%\Programs\CurseForge\CurseForge.exe"
        ),
    ]
    for path in candidates:
        if path and os.path.isfile(path):
            return path
    return None


def kill_app() -> None:
    subprocess.run(
        ["taskkill", "/IM", "CurseForge.exe", "/F", "/T"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    time.sleep(2)


def launch_app(exe: str) -> None:
    # DETACHED so CurseForge keeps running after this script exits.
    subprocess.Popen(
        [exe, ACCESSIBILITY_FLAG],
        creationflags=getattr(subprocess, "DETACHED_PROCESS", 0),
        close_fds=True,
    )


def wait_until_ready(timeout: float = 40.0):
    """Wait for a CurseForge window whose accessibility tree is populated."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        window = find_window(2.0)
        if window is not None and accessibility_is_on(window):
            return window
        time.sleep(1.0)
    return None


def ensure_ready(exe_override: str | None, relaunch: bool, timeout: float):
    """Return a ready-to-drive CurseForge window, launching/relaunching as needed.

    Returns (window, error_message). On success error_message is None.
    """
    window = find_window(2.0)
    if window is not None and accessibility_is_on(window):
        return window, None  # already running correctly

    exe = find_exe(exe_override)
    if exe is None:
        return None, (
            "Could not find CurseForge.exe. Pass its path with "
            "--exe \"C:\\path\\to\\CurseForge.exe\"."
        )

    if window is not None:
        # Running, but accessibility is off -> must restart with the flag.
        if not relaunch:
            return None, (
                "CurseForge is running without accessibility enabled. "
                "Re-run without --no-relaunch, or restart it with "
                f"{ACCESSIBILITY_FLAG}."
            )
        print("CurseForge is running without the accessibility flag; restarting it...")
        kill_app()

    print(f"Launching CurseForge with {ACCESSIBILITY_FLAG} ...")
    launch_app(exe)
    window = wait_until_ready(timeout)
    if window is None:
        return None, (
            "CurseForge did not become ready in time. Try increasing "
            "--timeout, or launch it manually with the accessibility flag."
        )
    return window, None


def find_window(timeout: float = 10.0):
    """Return the top-level CurseForge window, or None if not found in time."""
    win = auto.WindowControl(
        searchDepth=1, ClassName=WINDOW_CLASS, SubName=WINDOW_NAME_CONTAINS
    )
    if win.Exists(timeout, 0.5):
        return win
    # Fall back to scanning direct children of the desktop (some builds report
    # the top-level element as a Pane rather than a Window).
    for child in auto.GetRootControl().GetChildren():
        if WINDOW_NAME_CONTAINS in (child.Name or ""):
            return child
    return None


def all_buttons(window):
    """Return [(control, name, enabled), ...] for every button under `window`."""
    out = []

    def walk(ctrl, depth=0):
        if depth > 40:
            return
        for c in ctrl.GetChildren():
            if c.ControlType == auto.ControlType.ButtonControl:
                out.append((c, c.Name or "", c.IsEnabled))
            walk(c, depth + 1)

    walk(window)
    return out


def accessibility_is_on(window) -> bool:
    """CurseForge without --force-renderer-accessibility exposes only empty panes."""
    return len(all_buttons(window)) > 0


def invoke(control) -> bool:
    """Activate a control the most reliable way available."""
    pattern = control.GetInvokePattern()
    if pattern is not None:
        pattern.Invoke()
        return True
    legacy = control.GetLegacyIAccessiblePattern()
    if legacy is not None:
        legacy.DoDefaultAction()
        return True
    # Last resort: a real mouse click (needs the window visible, not minimized).
    control.Click(simulateMove=False)
    return True


def click_by_name(window, name: str, exact: bool = True) -> bool:
    for control, btn_name, enabled in all_buttons(window):
        matches = btn_name == name if exact else name.lower() in btn_name.lower()
        if matches:
            if not enabled:
                print(f"Button {btn_name!r} is disabled (nothing to do).")
                return True
            print(f"Invoking button {btn_name!r} ...")
            return invoke(control)
    return False


def click_update_all(window) -> bool:
    """Click the 'Update all' button.

    CurseForge appends the pending count, e.g. 'Update all (3)', so match by
    prefix rather than exact name.
    """
    for control, btn_name, enabled in all_buttons(window):
        if btn_name == "Update all" or btn_name.startswith("Update all"):
            if not enabled:
                print(f"{btn_name!r} is disabled — nothing to update.")
                return True
            print(f"Invoking {btn_name!r} ...")
            return invoke(control)
    return False


def click_each_update(window) -> int:
    """Click every per-addon 'Update' button (name is exactly 'Update').

    Each click mutates the list (the row flips to 'Up to date' and its button
    disappears), so re-query from scratch after every click.
    """
    clicked = 0
    while True:
        target = None
        for control, btn_name, enabled in all_buttons(window):
            if btn_name == "Update" and enabled:
                target = control
                break
        if target is None:
            break
        print(f"Invoking per-addon 'Update' button #{clicked + 1} ...")
        invoke(target)
        clicked += 1
        window.SetFocus()
        time.sleep(0.8)  # let the row update before re-scanning
        if clicked > 200:  # safety valve against an unexpected loop
            break
    return clicked


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--list",
        action="store_true",
        help="List every button the CurseForge window exposes, then exit.",
    )
    parser.add_argument(
        "--each",
        action="store_true",
        help="Click each individual per-addon 'Update' button instead of 'Update all'.",
    )
    parser.add_argument(
        "--name",
        default=None,
        help="Click an arbitrary button by exact name (e.g. --name Sync). "
        "Default behavior (no --name) clicks 'Update all'.",
    )
    parser.add_argument(
        "--contains",
        action="store_true",
        help="Match --name as a substring instead of an exact name.",
    )
    parser.add_argument(
        "--exe",
        default=None,
        help="Path to CurseForge.exe (auto-detected if omitted).",
    )
    parser.add_argument(
        "--no-relaunch",
        action="store_true",
        help="Do not launch or restart CurseForge; only drive it if already "
        "running with accessibility enabled.",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=40.0,
        help="Seconds to wait for CurseForge to launch and become ready.",
    )
    parser.add_argument(
        "--no-pause",
        action="store_true",
        help="Don't wait for a keypress when finished (only matters for "
        "double-click/standalone-exe launches).",
    )
    args = parser.parse_args()

    if args.no_relaunch:
        window = find_window(args.timeout)
        if window is None or not accessibility_is_on(window):
            print(
                "CurseForge is not running with accessibility enabled, and "
                "--no-relaunch was given.",
                file=sys.stderr,
            )
            return 1
    else:
        window, error = ensure_ready(args.exe, relaunch=True, timeout=args.timeout)
        if window is None:
            print(error, file=sys.stderr)
            return 1

    if args.list:
        print(f"Buttons in {window.Name!r}:")
        for _, name, enabled in all_buttons(window):
            label = name if name else "<unnamed>"
            # Trim the long per-addon row labels for readability.
            if len(label) > 70:
                label = label[:67] + "..."
            print(f"  [{'x' if enabled else ' '}] {label}")
        return 0

    if args.each:
        n = click_each_update(window)
        print(f"Clicked {n} per-addon 'Update' button(s).")
        return 0 if n else 1

    if args.name is not None:
        if click_by_name(window, args.name, exact=not args.contains):
            print("Done.")
            return 0
        print(
            f"No button matching {args.name!r} found. "
            f"Run with --list to see available buttons.",
            file=sys.stderr,
        )
        return 1

    # Default: click "Update all" (matched by prefix, tolerating the count suffix).
    if click_update_all(window):
        print("Done.")
        return 0
    print(
        "No 'Update all' button found. Run with --list to see available "
        "buttons, or --each to click individual update buttons.",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    exit_code = main()
    # When double-clicked as a standalone .exe, keep the window open to read output.
    if _double_clicked() and "--no-pause" not in sys.argv:
        try:
            input("\nPress Enter to close this window...")
        except (EOFError, KeyboardInterrupt):
            pass
    raise SystemExit(exit_code)
