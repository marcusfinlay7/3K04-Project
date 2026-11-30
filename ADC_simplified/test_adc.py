"""Six ADC unit tests, matching T-ADC-01 to T-ADC-06 in the testing plan.

Each test has three steps: SET UP, ACT and CHECK.
self.assertEqual(actual, expected) checks that the two values match.
True means allowed/successful; False means denied/unsuccessful.
Run this file to see a separate result for each test.
"""

import unittest

from access_control import AccessControl
from communication_link import CommunicationLink
from event_logger import EventLogger
from inventory_manager import InventoryManager
from mode_manager import ModeManager
from simulated_hms import SimulatedHMS


# unittest runs each method whose name starts with test_.
class ADCTests(unittest.TestCase):
    def test_01_nurse_permissions(self):
        """T-ADC-01: a nurse may dispense but may not replenish."""
        # SET UP: create access control and sign in as a nurse.
        access = AccessControl(EventLogger())
        login_result = access.Authenticate("12345")
        nurse = login_result.user

        # ACT: ask which actions this nurse may perform.
        can_dispense = access.hasPermission(nurse, "dispense")
        can_replenish = access.hasPermission(nurse, "replenish")

        # CHECK: login succeeds, dispensing is allowed, replenishment is denied.
        self.assertEqual(login_result.success, True)
        self.assertEqual(can_dispense, True)
        self.assertEqual(can_replenish, False)

    def test_02_add_replenished_stock(self):
        """T-ADC-02 / FR-INV-05: adding 5 replenished units to 20 gives 25."""
        # SET UP: create one medicine with 20 units.
        medicine = {"medicationId": "001", "name": "Ibuprofen", "quantity": 20, "capacity": 50}
        inventory = InventoryManager([medicine])

        # ACT: record 5 units that have been successfully replenished.
        change_accepted = inventory.addStock("001", 5)
        current_stock = inventory.getStock("001")

        # CHECK: the addition succeeds and the recorded stock becomes 25.
        self.assertEqual(change_accepted, True)
        self.assertEqual(current_stock, 25)

    def test_03_reject_insufficient_stock(self):
        """T-ADC-03: a request for 21 fails when only 20 are available."""
        # SET UP: create a fresh medicine with 20 units.
        medicine = {"medicationId": "001", "name": "Ibuprofen", "quantity": 20, "capacity": 50}
        inventory = InventoryManager([medicine])

        # ACT: try to remove more stock than exists.
        change_accepted = inventory.removeStock("001", 21)
        stock_left = inventory.getStock("001")

        # CHECK: the request fails and stock is unchanged.
        self.assertEqual(change_accepted, False)
        self.assertEqual(stock_left, 20)

    def test_04_block_operations_in_fault_mode(self):
        """T-ADC-04: Fault mode blocks medication operations."""
        # SET UP: create mode management and enter Fault mode.
        mode = ModeManager(EventLogger())
        mode.setMode("Fault")

        # ACT: ask whether medication operations are allowed.
        can_dispense = mode.isOperationAllowed("dispense")
        can_replenish = mode.isOperationAllowed("replenish")

        # CHECK: the cabinet is in Fault mode and both operations are blocked.
        self.assertEqual(mode.getMode(), "Fault")
        self.assertEqual(can_dispense, False)
        self.assertEqual(can_replenish, False)

    def test_05_keep_update_without_acknowledgment(self):
        """T-ADC-05: keep an update until HMS confirms receiving it."""
        # SET UP: the fake HMS receives the next message but withholds its reply.
        fake_hms = SimulatedHMS()
        fake_hms.failNextMessage("drop_ack")
        communication = CommunicationLink(fake_hms, EventLogger())
        update = {"medicationId": "001", "quantity": 18}

        # ACT: send the update and look at the waiting queue.
        delivery_confirmed = communication.sendMessage("inventory", update)
        waiting_updates = communication.getPending()

        # CHECK: delivery is unconfirmed and one update is still waiting.
        self.assertEqual(delivery_confirmed, False)
        self.assertEqual(len(waiting_updates), 1)

    def test_06_record_dispensing_activity(self):
        """T-ADC-06: record who dispensed which medicine, how much and when."""
        # SET UP: create an empty log and identify the nurse.
        log = EventLogger()
        log.setUser("12345")

        # ACT: record a successful two-unit dispense and read the first entry.
        log.logEvent("dispense", "Dispensed 2 units", medicationId="001",
                     quantityChange=-2, outcome="success")
        entry = log.getEvents()[0]

        # CHECK: the entry contains the expected activity details and a time.
        self.assertEqual(entry["eventType"], "dispense")
        self.assertEqual(entry["userId"], "12345")
        self.assertEqual(entry["medicationId"], "001")
        self.assertEqual(entry["quantityChange"], -2)
        self.assertEqual(entry["outcome"], "success")
        self.assertNotEqual(entry["timestamp"], "")


if __name__ == "__main__":
    unittest.main()
