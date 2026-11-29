"""Start the ADC window and the real Monitoring dashboard together."""

import argparse
import gc
import os
from pathlib import Path
import subprocess
import sys
from threading import Thread


def _use_project_environment():
    """Launch with the installed project interpreter without running setup."""
    folder = Path(__file__).resolve().parent
    environment = folder / ".venv"
    if Path(sys.prefix).resolve() == environment.resolve():
        return
    python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not python.is_file():
        print("Run integration/setup.py once before starting the app.", file=sys.stderr)
        raise SystemExit(1)
    try:
        result = subprocess.run([str(python), "-B", str(folder / "run.py"), *sys.argv[1:]])
    except OSError as error:
        print(f"Could not start the project environment: {error}", file=sys.stderr)
        raise SystemExit(1)
    except KeyboardInterrupt:
        raise SystemExit(130)
    raise SystemExit(result.returncode)


if __name__ == "__main__":
    _use_project_environment()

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
