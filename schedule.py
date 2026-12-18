"""Install, inspect or remove the daily macOS LaunchAgent for this checkout."""
import argparse
import hashlib
import os
from pathlib import Path
import plistlib
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
CHECKOUT = hashlib.sha256(str(ROOT).encode()).hexdigest()[:10]
LABEL = f"org.openlaw.{ROOT.name}.{CHECKOUT}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["enable", "status", "disable"])
    parser.add_argument("--hour", type=int, choices=range(24), metavar="0–23", default=8)
    parser.add_argument("--minute", type=int, choices=range(60), metavar="0–59", default=0)
    args = parser.parse_args()
    if sys.platform != "darwin":
        sys.exit("On Linux, schedule watch.py with cron or your preferred scheduler.")
    agents = Path.home() / "Library/LaunchAgents"
    plist = agents / (LABEL + ".plist")
    domain = f"gui/{os.getuid()}"
    service = f"{domain}/{LABEL}"
    status = subprocess.run(["launchctl", "print", service], capture_output=True)
    if args.action == "status":
        print(f"{LABEL} is {'loaded' if status.returncode == 0 else 'inactive'}.")
        if plist.exists():
            print(plist)
        return
    if args.action == "disable":
        if status.returncode == 0:
            subprocess.run(["launchctl", "bootout", service], check=True)
        plist.unlink(missing_ok=True)
        print("Daily scan disabled.")
        return

    codex = shutil.which(os.environ.get("CODEX_BIN", "codex"))
    if not codex:
        sys.exit("Codex CLI is missing. Set CODEX_BIN or put codex on PATH.")
    if status.returncode == 0:
        subprocess.run(["launchctl", "bootout", service], check=True)
    agents.mkdir(parents=True, exist_ok=True)
    # Background LaunchAgents cannot necessarily read Documents or Desktop.
    runtime = Path.home() / "Library/Application Support/Open Law Toolkit" / LABEL
    runtime.mkdir(mode=0o700, parents=True, exist_ok=True)
    private = ROOT / "private"
    background_data = runtime / "private"
    if private.is_symlink():
        if private.resolve() != background_data:
            sys.exit(f"Existing private link points outside the expected runtime: {private}")
    else:
        if background_data.exists():
            sys.exit(f"Background data already exists at {background_data}. Reconnect the private link.")
        if private.exists():
            private.rename(background_data)
        else:
            background_data.mkdir(mode=0o700)
        private.symlink_to(background_data, target_is_directory=True)
    for required in ("watch.py", "codex_runner.py", "watch.json"):
        shutil.copy2(ROOT / required, runtime / required)
    definition = {
        "Label": LABEL,
        "WorkingDirectory": str(runtime),
        "ProgramArguments": [sys.executable, str(runtime / "watch.py"), "--notify"],
        "EnvironmentVariables": {
            "CODEX_BIN": codex,
            "PATH": "/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin",
        },
        "StartCalendarInterval": dict(Hour=args.hour, Minute=args.minute),
        "StandardOutPath": str(background_data / "schedule.log"),
        "StandardErrorPath": str(background_data / "schedule-error.log"),
    }
    plist.write_bytes(plistlib.dumps(definition))
    subprocess.run(["launchctl", "bootstrap", domain, str(plist)], check=True)
    print(f"Daily scan enabled at {args.hour:02d}:{args.minute:02d} local time.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.SubprocessError) as error:
        sys.exit(str(error))
