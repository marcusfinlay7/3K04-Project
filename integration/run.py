"""Start the ADC window and the real Monitoring dashboard together."""

import argparse
import gc
from hashlib import sha256
from importlib.util import find_spec
import os
from pathlib import Path
import subprocess
import sys
from threading import Thread


def _prepare_runtime():
    """Set up this clone's environment before importing any HMS dependencies."""
    if sys.version_info < (3, 11):
        raise RuntimeError("Install Python 3.11 or newer, then run this file again.")
    folder = Path(__file__).resolve().parent
    environment = folder / ".venv"
    python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")

    if Path(sys.prefix).resolve() != environment.resolve():
        if not python.is_file():
            print("First run: creating the project's Python environment...", flush=True)
            subprocess.run([sys.executable, "-m", "venv", str(environment)], check=True)
        # Use the same environment regardless of the IDE's selected interpreter.
        result = subprocess.run([str(python), "-B", str(folder / "run.py"), *sys.argv[1:]])
        raise SystemExit(result.returncode)

    requirements = folder / "requirements.txt"
    hms_requirements = folder.parent / "project b" / "requirements.txt"
    signature = sha256(requirements.read_bytes() + hms_requirements.read_bytes()).hexdigest()
    marker = environment / ".integration-requirements"
    installed = find_spec("flask") is not None and find_spec("tzdata") is not None
    if not installed or not marker.is_file() or marker.read_text(encoding="utf-8") != signature:
        print("Setting up the required packages. First setup needs internet access...", flush=True)
        subprocess.run([sys.executable, "-m", "pip", "install", "--disable-pip-version-check",
                        "-r", str(requirements)], check=True)
        marker.write_text(signature, encoding="utf-8")


# Running this file prepares its environment. Importing it for tests does not.
if __name__ == "__main__":
    try:
        _prepare_runtime()
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f"Setup failed: {error}", file=sys.stderr)
        raise SystemExit(1)
    except KeyboardInterrupt:
        raise SystemExit(130)

import tkinter as tk

# Support both `python integration/run.py` and `python -m integration.run`.
if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from integration.session import IntegrationSession
from config import GUI_POLL_MS
from gui import ADCApp
from werkzeug.serving import make_server


class DashboardServer:
    def __init__(self, app, port=5000):
        self._server = make_server("127.0.0.1", port, app, threaded=True)
        self.port = self._server.server_port
        self._thread = Thread(target=self._server.serve_forever, daemon=True)

    def start(self):
        self._thread.start()

    def close(self):
        if self._thread.is_alive():
            self._server.shutdown()
            self._thread.join(timeout=5)
        self._server.server_close()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run the connected ADC and Monitoring System")
    parser.add_argument("--port", type=int, default=5000)
    parser.add_argument("--db", type=Path, help="Use a specific Monitoring SQLite file")
    parser.add_argument("--cabinet-id", default="ADC-LIVE-01")
    args = parser.parse_args(argv)
    if not 1 <= args.port <= 65535:
        parser.error("Port must be between 1 and 65535.")

    server = None
    root = None
    automatic_gc = gc.isenabled()
    try:
        session = IntegrationSession(args.db, args.cabinet_id)
        server = DashboardServer(session.app, args.port)
        root = tk.Tk()
        ADCApp(root, session.controller)

        # Tk objects must be collected on the GUI thread. Flask request threads
        # must not trigger cyclic collection of closed Tk windows/variables.
        gc.disable()

        def collect_gui_objects():
            gc.collect()
            root.after(1000, collect_gui_objects)

        root.after(1000, collect_gui_objects)

        def poll_monitoring():
            session.poll_monitoring()
            root.after(GUI_POLL_MS, poll_monitoring)

        root.after(GUI_POLL_MS, poll_monitoring)
        server.start()
        print(f"Monitoring dashboard: http://127.0.0.1:{server.port}/login", flush=True)
        print(f"Connected cabinet: {session.adapter.cabinet_id}", flush=True)
        print(f"Monitoring database: {session.db_path}", flush=True)
        print("ADC Tester ID: 99999 | Monitoring Technician: 103 / PIN 3333", flush=True)
        print("Close the ADC window to stop both applications.", flush=True)
        root.mainloop()
    except KeyboardInterrupt:
        return 0
    except (OSError, ValueError, tk.TclError) as error:
        print(f"Could not start integration: {error}", file=sys.stderr)
        return 1
    finally:
        if server is not None:
            server.close()
        if root is not None:
            try:
                root.destroy()
            except tk.TclError:
                pass
            root = None
        gc.collect()
        if automatic_gc:
            gc.enable()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
