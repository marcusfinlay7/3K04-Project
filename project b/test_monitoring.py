"""Six unit tests for the Monitoring System. Run: py test_monitoring.py"""

import tempfile
from datetime import datetime
from unittest.mock import Mock, patch

import protocol
import inventory_supervision
import alarm_management
import cabinet_health
import authentication
from storage import Storage


def test_protocol():
    # T-MON-01: Invalid inventory must be rejected.
    message = {
        "adc_id": "ADC-01", "event_id": "invalid-test", "type": "inventory",
        "timestamp": "2026-11-29T12:00:00+00:00",
        "data": {"medication": "Ibuprofen", "quantity": -5},
    }
    try:
        protocol.validate(message)
    except protocol.InvalidMessage:
        return True
    return False


def test_storage():
    # T-MON-02: An older inventory update must not replace a newer one.
    with tempfile.TemporaryDirectory() as folder:
        store = Storage(f"{folder}/test.db")
        first = store.set_inventory("ADC-01", "Ibuprofen", 10, False, "2026-11-29T12:00:00+00:00")
        old = store.set_inventory("ADC-01", "Ibuprofen", 2, True, "2026-11-29T11:00:00+00:00")
        items = store.inventory("ADC-01")
        return first and not old and len(items) == 1 and items[0]["quantity"] == 10


def test_inventory():
    # T-MON-03: Stock below the threshold must trigger a low-stock alarm.
    store = Mock()
    store.set_inventory.return_value = True
    when = "2026-11-29T12:00:00+00:00"
    result = inventory_supervision.apply_inventory(store, "ADC-01", "Ibuprofen", 2, when)
    return (
        result is True
        and store.set_inventory.call_args.args == ("ADC-01", "Ibuprofen", 2, True, when)
        and store.open_alarm.call_args.args == (
            "ADC-01", "inventory:Ibuprofen", "informational", "Low inventory: Ibuprofen", when
        )
        and store.open_alarm.call_count == 1
    )


def test_alarms():
    # T-MON-04: Acknowledging an alarm must not resolve the fault.
    store = Mock()
    store.acknowledge_alarm.return_value = True
    with patch.object(alarm_management, "has_permission", return_value=True):
        result = alarm_management.acknowledge(store, "ADC-01", "fault:door", "103")
    return (
        result is True
        and store.acknowledge_alarm.call_count == 1
        and store.acknowledge_alarm.call_args.args[:3] == ("ADC-01", "fault:door", "103")
        and store.add_event.call_count == 1
        and store.add_event.call_args.args[2] == "acknowledgment"
        and store.resolve_alarm.call_count == 0
    )


def test_health():
    # T-MON-05: A timed-out ADC must become OFFLINE with UNKNOWN health.
    cabinet = {
        "adc_id": "ADC-01", "connection": "ONLINE", "health": "HEALTHY",
        "last_seen": "2026-11-29T11:59:44+00:00",
    }
    store = Mock()
    store.cabinets.return_value = [cabinet]
    store.cabinet.return_value = cabinet
    cabinet_health.check_timeouts(store, now=datetime.fromisoformat("2026-11-29T12:00:00+00:00"))
    return (
        store.update_cabinet.call_count == 1
        and store.update_cabinet.call_args.args == ("ADC-01",)
        and store.update_cabinet.call_args.kwargs == {
            "connection": "OFFLINE", "health": "UNKNOWN", "needs_sync": 1
        }
        and store.add_event.call_count == 1
        and store.add_event.call_args.args[2] == "offline"
    )


def test_authentication():
    # T-MON-06: A nurse cannot acknowledge a technical alarm; a technician can.
    action = "acknowledge_system_alarm"
    return (
        not authentication.has_permission("101", action)
        and authentication.has_permission("103", action)
    )


if __name__ == "__main__":
    tests = [
        ("T-MON-01 Protocol", test_protocol),
        ("T-MON-02 Storage", test_storage),
        ("T-MON-03 Inventory", test_inventory),
        ("T-MON-04 Alarms", test_alarms),
        ("T-MON-05 Health", test_health),
        ("T-MON-06 Authentication", test_authentication),
    ]

    failures = 0
    for name, test in tests:
        try:
            passed = test()
            print(f"{name}: {'PASS' if passed else 'FAIL'}")
        except Exception as error:
            passed = False
            print(f"{name}: FAIL ({error})")
        if not passed:
            failures += 1

    print(f"\n{len(tests) - failures}/{len(tests)} tests passed")
    raise SystemExit(failures > 0)
