"""Create the integration environment and install its dependencies explicitly."""

import os
from pathlib import Path
import subprocess
import sys


def main():
    if sys.version_info < (3, 11):
        print("Install Python 3.11 or newer, then run this file again.", file=sys.stderr)
        return 1

    folder = Path(__file__).resolve().parent
    environment = folder / ".venv"
    python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    requirements = folder.parent / "project b" / "requirements.txt"

    try:
        if not python.is_file():
            print("Creating the project's Python environment...", flush=True)
            subprocess.run([sys.executable, "-m", "venv", str(environment)], check=True)

        print("Installing required packages...", flush=True)
        subprocess.run(
            [str(python), "-m", "pip", "install", "--disable-pip-version-check",
             "-r", str(requirements)],
            check=True,
        )
    except (OSError, subprocess.CalledProcessError) as error:
        print(f"Setup failed: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130

    print("Setup complete. Select this interpreter in your IDE:")
    print(python)
    print("Or run the app with:")
    if os.name == "nt":
        print(f'& "{python}" "{folder / "run.py"}"')
    else:
        import shlex
        print(shlex.join([str(python), str(folder / "run.py")]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
