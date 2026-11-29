"""Translate ADC packets into calls to the real MonitoringSystem receiver.

Only inventory, mode/health, heartbeats and sync markers cross this boundary.
The simulation controls match SimulatedHMS so existing Tester buttons operate
on this connection. A paused connection does not pause either application.
"""

from copy import deepcopy
from datetime import datetime, timezone
import sqlite3


REPORT_TYPES = frozenset({"mode", "health", "inventory", "sync_complete"})


class MonitoringAdapter:
    def __init__(self, monitor, cabinet_id="ADC-LIVE-01", wall_clock=None):
        if not isinstance(cabinet_id, str) or not cabinet_id.strip() or len(cabinet_id) > 80:
            raise ValueError("Cabinet ID must contain 1 to 80 characters.")
        self.monitor = monitor
        self.cabinet_id = cabinet_id
        self._wall_clock = wall_clock or (lambda: datetime.now(timezone.utc))
        self._connected = True
        self._next_failure = "none"
        self._miss_heartbeats = False
        self._mode = "Normal"
        self._health = "Normal"
        self._packets = {}
        self._received = []
        self.needs_sync = True
        self.last_error = ""

    def receive(self, message):
        """Return a matching ACK only after Monitoring accepts the actual message."""
        try:
            event = self._event(message)
        except (ValueError, TypeError, KeyError) as error:
            self.last_error = str(error)
            return None
        if not self._connected:
            return None

        heartbeat = message["type"] == "heartbeat"
        failure = "none" if heartbeat else self._next_failure
        if not heartbeat:
            self._next_failure = "none"
        if failure == "drop_message":
            return None
        try:
            result = self.monitor.receive(deepcopy(event))
        except (OSError, TimeoutError, sqlite3.Error) as error:
            self.last_error = f"Monitoring could not accept the message: {error}"
            self.needs_sync = True
            return None
        if not isinstance(result, dict) or result.get("ok") is not True:
            self.last_error = str(result.get("error", "Message rejected")) if isinstance(result, dict) else "Invalid receiver response"
            return None

        self.last_error = ""
        self._received.append(deepcopy(message))
        if failure == "drop_ack" or (heartbeat and self._miss_heartbeats):
            return None
        if failure == "invalid_ack":
            return {"type": "invalid", "messageId": message["id"]}
        if failure == "mismatched_ack":
            return {"type": "ack", "messageId": "different-message"}
        return {"type": "heartbeat_ack" if heartbeat else "ack", "messageId": message["id"]}

    def setConnected(self, connected):
        self._connected = bool(connected)
        if not self._connected:
            self.needs_sync = True

    def failNextMessage(self, failure):
        if failure not in {"none", "drop_message", "drop_ack", "invalid_ack", "mismatched_ack"}:
            raise ValueError("Unsupported communication simulation.")
        self._next_failure = failure

    def setMissingHeartbeats(self, enabled):
        self._miss_heartbeats = bool(enabled)

    def restore(self):
        self.setConnected(True)
        self._next_failure = "none"
        self._miss_heartbeats = False

    def getStatus(self):
        return {"connected": self._connected, "nextFailure": self._next_failure,
                "missingHeartbeats": self._miss_heartbeats, "lastError": self.last_error}

    def getReceived(self):
        return deepcopy(self._received)

    def _event(self, message):
        if not isinstance(message, dict):
            raise ValueError("ADC packet must be a dictionary.")
        message_id = message.get("id")
        kind = message.get("type")
        payload = message.get("payload")
        if not isinstance(message_id, str) or not message_id.strip():
            raise ValueError("ADC packet needs a message ID.")
        if kind not in REPORT_TYPES | {"heartbeat"}:
            raise ValueError("Message type is outside the integration scope.")
        if not isinstance(payload, dict):
            raise ValueError("ADC payload must be a dictionary.")
        previous = self._packets.get(message_id)
        if previous is not None:
            if previous["packet"] != message:
                raise ValueError("A message ID cannot be reused with different contents.")
            return previous["event"]

        if kind == "mode":
            mode = payload["mode"]
            if mode not in {"Normal", "Maintenance", "Fault"}:
                raise ValueError("Unknown ADC mode.")
            self._mode = mode
            data = {"status": self._status()}
            target_kind = "health"
        elif kind == "health":
            health = payload["health"]
            if health not in {"Normal", "Degraded"}:
                raise ValueError("Unknown ADC health.")
            self._health = health
            data = {"status": self._status()}
            target_kind = "health"
        elif kind == "inventory":
            data = {"medication": payload["medicationId"], "quantity": payload["quantity"]}
            target_kind = kind
        else:
            data = {}
            target_kind = kind

        event = {"adc_id": self.cabinet_id, "event_id": message_id, "type": target_kind,
                 "timestamp": self._wall_clock().isoformat(timespec="microseconds"), "data": data}
        # Freeze before testing the connection so outage retries keep the original time.
        self._packets[message_id] = {"packet": deepcopy(message), "event": event}
        return event

    def _status(self):
        if self._mode == "Fault":
            return "FAULT"
        if self._mode == "Maintenance":
            return "MAINTENANCE"
        return "DEGRADED" if self._health == "Degraded" else "HEALTHY"
