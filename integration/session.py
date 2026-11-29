"""Compose the real applications and run shared startup/recovery work."""

from datetime import datetime, timezone
from pathlib import Path
import sqlite3
import sys
import time
from uuid import uuid4

# Resolve the existing application folders directly from this file's location.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "ADC_simplified"))
sys.path.insert(0, str(PROJECT_ROOT / "project b"))

from adc_controller import ADCController
from app import create_app
from config import TIMINGS
from .adapter import MonitoringAdapter, REPORT_TYPES


class IntegrationSession:
    def __init__(self, db_path=None, cabinet_id="ADC-LIVE-01", *,
                 clock=time.monotonic, wall_clock=None, timings=TIMINGS):
        self.clock = clock
        self.wall_clock = wall_clock or (lambda: datetime.now(timezone.utc))
        self.timings = timings
        if db_path is None:
            folder = Path(__file__).resolve().parent / "data"
            stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            db_path = folder / f"demo-{stamp}-{uuid4().hex[:8]}.db"
        self.db_path = str(db_path)
        self.app = create_app(self.db_path, start_simulator=False, seed_demo=False)
        self.monitor = self.app.monitor
        self.adapter = MonitoringAdapter(self.monitor, cabinet_id, self.wall_clock)
        self.controller = ADCController(clock, timings, self.wall_clock,
                                        transport=self.adapter, report_types=REPORT_TYPES)
        self._next_sync = clock()
        self.poll_monitoring()

    def tick(self):
        """Headless/test equivalent of the GUI's two periodic callbacks."""
        self.controller.tick()
        self.poll_monitoring()

    def poll_monitoring(self):
        """Keep timeout checks running even while the adapter is disconnected."""
        try:
            self.monitor.check_timeouts(self.wall_clock())
        except (OSError, sqlite3.Error) as error:
            self.adapter.last_error = f"Monitoring timeout check failed: {error}"
            self.adapter.needs_sync = True
            return
        if not self.adapter.getStatus()["connected"]:
            self._next_sync = self.clock()
            return
        if self.adapter.needs_sync and self.clock() >= self._next_sync:
            # Only a fresh completed snapshot clears this request. An old sync
            # marker retried after an outage must not cancel recovery work.
            if self.controller.reportSnapshot():
                self.adapter.needs_sync = False
            self._next_sync = self.clock() + self.timings.message_retry
