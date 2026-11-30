# Deliverable 3 demo preparation: questions and answers

Prepared November 30, 2026, from the two group-report PDFs, the Deliverable 3 instructions and all three rubrics, Week 10 and Week 11 slides, and the current implementation.

This is a practice bank of **120 possible questions**, with suggested answers beside them. The questions focus on explaining our document, software responsibilities, safety reasoning, testing and integration decisions. They are practice prompts, not predictions of the exact questions the TAs will ask. Say the answers in your own words and be ready to point to an example.

## Where to focus

| Demo area | Marks | Practice questions |
|---|---:|---|
| FMEA for both parts | 15 | Q9-Q38 |
| Testing plans for both parts | 15 | Q39-Q72 |
| Integration plan | 10 | Q73-Q84 |
| Retrospective | 10 | Q99-Q104 |
| Reasoning at the boundary | 10 | Q85-Q98 |
| Whole-team understanding | 10 | All core sections, especially the part you did not build |
| Working integration bonus | Up to 10, with the demo capped at 70 | Q105-Q114 and the live rehearsal |

**If time is short:** start with Q1, Q3, Q10, Q19, Q29, Q39, Q44, Q51, Q55, Q57, Q65, Q66, Q73, Q75, Q78, Q85-Q87, Q99-Q101 and Q114. Then have each person explain one ADC FMEA row, one Monitoring FMEA row, and one test from each part without help.

The instructions explicitly assess the ethics reflection in the **written submission only**, so Q115-Q120 are optional background preparation.

## Read these notes before rehearsing

- The requested `deliverable-3-3k04.pdf` contains the fuller testing plans. `Deliverable3_3K04.pdf` has an empty ADC testing table. Both have unfinished introduction/outcome, work-division and ethics/assumptions content. The fuller PDF also has broken table-of-contents bookmarks and an old Deliverable 1 title/date. These are document gaps to finish; this guide does not silently fill them in as completed work.
- **Branch coverage is the chosen target.** Passing six tests per part does not establish 100% branch coverage or complete satisfaction of every requirement.
- **The live connection carries inventory totals, mode/health, heartbeats and synchronization markers, with acknowledgments returning.** Detailed ADC alarms and staff activity records stay local. HMS can create its own low-stock alarms from the received inventory.
- **Use the actual demo timings:** ADC heartbeats every 5 seconds, a 1-second heartbeat response window, and retries every 10 seconds; HMS marks an ADC offline after 15 seconds without a valid message. Allow about 20 seconds plus a browser refresh when demonstrating loss. The lecture's 2-second examples are not our settings.
- A requirement describes intended behavior; a test supplies evidence for specific cases. In particular, `SR-ADC-03` still has a TBD response time. Monitoring storage-failure handling, every security case, and complete recovery behavior are not all established by the six documented tests.
- Two useful specification details to clarify: `SR-MON-03` describes low stock as threshold **or** an ADC flag, but the code uses an explicit flag in preference to the threshold; the current adapter sends no flag, so the live demo uses the threshold. Also, health can update before `sync_complete`; the synchronization-pending indicator is separate. Avoid claiming an all-or-nothing recovery display.

## 1. Big picture and scope

| ID | Possible question | Suggested answer |
|---|---|---|
| Q1 | What is the purpose of your system? | The ADC handles local medication access, dispensing, replenishment and stock records. The Hospital Monitoring System, or HMS, receives cabinet information and presents inventory, health and connection status to hospital staff. Together they support safe local operation and central awareness. |
| Q2 | What is Deliverable 3 asking you to demonstrate? | We need to explain the FMEA and testing plan for each part, how we planned and attempted integration, what problems or risks we found, and what we would change. Every member must understand both parts and the boundary. A working integration earns a separate bonus. |
| Q3 | What currently works across the boundary? | ADC inventory changes reach the real HMS receiver and dashboard. Mode and health reports, heartbeats, acknowledgments, startup snapshots and recovery synchronization are connected. We can demonstrate a dispense, a restock, an interruption and recovery. Detailed ADC alarms and staff audit history are outside the current connection. |
| Q4 | Which part owns the medication quantity? | The ADC owns the local stock record and changes it after confirmed simulated movement. HMS stores a monitored copy of the quantities it receives. HMS does not dispense medication or command a physical stock change. |
| Q5 | Is this connected to real dispensing hardware? | No. `HardwareInterface` simulates compartments, locks, closure sensors and movement outcomes. It lets us demonstrate normal, failed and partial operations. The project provides evidence about this software prototype, not validation of a physical medical device. |
| Q6 | Why does the Monitoring System have safety responsibilities if it does not dispense? | Staff make decisions from its display. Incorrect stock can lead to a missed refill, and stale HEALTHY status can encourage reliance on an unavailable cabinet. Monitoring must represent uncertainty and reject bad data to reduce those risks. |
| Q7 | If integration fails during the demo, does the whole deliverable fail? | No. The base assessment covers the safety analyses, tests, integration plan, retrospective and understanding. We should explain the failure honestly and show evidence from each part. The working-integration bonus requires a real live connection, and cannot raise the demo above 70/70. |
| Q8 | How was the work divided, and what should every member know? | The checklist assigns FMEA to Deborah/Karim, testing to Marcus/Nathan, integration to Marcus, retrospective to Marcus/Nathan, and introduction, ethics and assumptions to Emma. The report assigns outgoing integration work to the ADC team and receiver/display checks to the HMS team. Confirm these match actual contributions; everyone must explain both parts. |

## 2. Understanding and defending the FMEA

Basis: group report, Hazard Analysis; Week 11, slides 34-35 and 41.

| ID | Possible question | Suggested answer |
|---|---|---|
| Q9 | What does FMEA mean, and why did you do it? | Failure Modes and Effects Analysis examines how individual components can fail and follows the consequences through the system. We used it to identify unsafe outcomes and derive requirements that prevent, detect or limit those outcomes. |
| Q10 | What is the difference between a cause, failure mode, immediate effect and system effect? | For `F-MON-01`, a timeout check not running is a cause. Showing an offline cabinet as online is the failure mode. A stale ONLINE/HEALTHY display is the immediate effect. Staff relying on an unavailable cabinet and delaying medication is the system hazard or harm. |
| Q11 | Why is “the software fails” a weak FMEA entry? | It does not identify a component, a particular wrong behavior, or a concrete harm. A useful entry names something we can investigate and test, such as Cabinet Health failing to mark a silent ADC offline, with a resulting delay in obtaining medication. |
| Q12 | How did you choose components for your FMEA? | We worked through the modules and asked what each could do incorrectly, fail to do, or do too late. For ADC this includes access, inventory, modes, faults and hardware coordination. For HMS it includes validation, health, inventory, alarms, access and storage. This follows the lecture's Module-Guide walk. |
| Q13 | How much FMEA content does the assignment require? | At least five failure modes per part, with unique IDs and all required columns, plus three to five linked safety requirements per part. Our draft has nine failure modes and five safety requirements for each part. Extra rows still need meaningful causes and harms. |
| Q14 | What makes a safety requirement useful? | It specifies an observable protective behavior and identifies the failure modes it mitigates. For example, `SR-MON-01` gives a 15-second loss threshold and requires OFFLINE/UNKNOWN status. “The system shall be safe” gives us no specific behavior to implement or check. |
| Q15 | Why do the failure modes and safety requirements have IDs? | IDs make links precise. We can follow a hazard from an FMEA row to its mitigating safety requirement and then to a test. This helps reviewers see why a safeguard exists and which parts of it have evidence. |
| Q16 | Can one safety requirement mitigate several failure modes? | Yes. `SR-ADC-03` links to controller, mode, fault-handler and hardware-interface failures because detecting critical faults and blocking dispensing limits several unsafe paths. We still need to explain how it helps each row rather than treating a shared link as proof. |
| Q17 | Does the FMEA prove the system is completely safe? | No. It is a structured analysis of identified failure modes. We must implement and test the mitigations, review omissions and assumptions, and revise the analysis when the design changes. Our simulated hardware and limited tests also restrict what we can conclude. |
| Q18 | What would you improve in the current FMEA or safety requirements? | Some ADC causes, such as “software bug,” could name a more specific mechanism. `SR-ADC-03` needs its TBD response time resolved. We could also make the stale-display mitigation more direct and check that each broad requirement has enough tests. These are concrete improvements rather than a claim that every row is complete. |

## 3. ADC failure modes and safety requirements

For an FMEA answer, follow **component -> failure -> cause -> immediate effect -> harm -> mitigation**. The examples below explain the rows without claiming that every possible cause has been reproduced.

| ID | Possible question | Suggested answer |
|---|---|---|
| Q19 | Explain the ADC user-interface failure, `F-ADC-01`. | If the UI shows stale or incorrect information, staff may choose the wrong medicine or quantity. A missed refresh or incorrect displayed data is a plausible cause. `SR-ADC-04` addresses invalid/outdated data, but we also need a display-specific check; validating incoming data alone does not prove the screen stays current. |
| Q20 | Explain unauthorized access, `F-ADC-02`. | A permission or authentication error could expose restricted operations to an unauthorized person. That can enable unsafe medication access or changes. `SR-ADC-01` requires authorization checks on commands, and `SR-ADC-02` requires authentication, authorization and recording denied attempts. T-ADC-01 checks a role-permission example. |
| Q21 | Explain incorrect command processing, `F-ADC-03`. | The controller could process the wrong medication or quantity because of bad input or workflow logic. That could cause an incorrect dispense. `SR-ADC-01` requires command validation and `SR-ADC-03` requires protective behavior for critical faults. The controller checks the request and confirmed movement rather than trusting a button click. |
| Q22 | Explain inaccurate inventory, `F-ADC-04`. | If recorded stock differs from actual movement, staff may believe medication is available when it is not. Incorrect updates or synchronization can cause this. `SR-ADC-04` concerns valid/current data and `SR-ADC-05` concerns accurate activity and inventory records. The code records only confirmed movement, including partial movement. |
| Q23 | Explain the operating-mode failure, `F-ADC-05`. | If the cabinet remains in the wrong mode or permits the wrong operations, dispensing could remain available during unsafe conditions. `SR-ADC-03` requires a safe response to critical faults. `ModeManager` blocks dispensing and replenishment in Fault and Maintenance modes, while the controller also checks the user's role. |
| Q24 | Explain a fault-handler failure, `F-ADC-06`. | A fault could remain undetected or fail to trigger protective action, leaving the cabinet operating unsafely. Incorrect checks or thresholds are possible causes. `SR-ADC-03` requires detection, inhibition and notification. The current handler checks reported simulated faults and closure timing; it is not a general detector of every software failure. |
| Q25 | Explain event-log failure, `F-ADC-07`. | Missing records make dispensing and fault incidents difficult to investigate and can hide recurring problems or diversion. `SR-ADC-05` requires useful activity records, and `SR-ADC-02` includes recording unauthorized attempts. T-ADC-06 checks one record's contents, not storage failures or every logging path. |
| Q26 | Explain communication failure, `F-ADC-08`. | A dropped link can prevent HMS from receiving current inventory and health. Staff may then rely on outdated information. `SR-ADC-04` requires failures to be detected and safety decisions to avoid invalid/outdated data. The implementation retains unconfirmed updates, while HMS marks loss of communication explicitly. |
| Q27 | Explain the hardware-interface failure, `F-ADC-09`. | A mismatch between a software request and hardware execution could expose the wrong medication or move the wrong quantity. `SR-ADC-01`, `SR-ADC-03` and `SR-ADC-04` address validation, critical-fault response and trustworthy exchanged information. The controller checks returned medicine identity and confirmed quantity; these outcomes are simulated here. |
| Q28 | Summarize your five ADC safety requirements in plain language. | `SR-ADC-01`: validate medication commands. `02`: authenticate and restrict access. `03`: detect critical faults and block unsafe dispensing. `04`: use valid/current data and detect communication problems. `05`: keep accurate activity and inventory records. Each requirement is broader than a single passing unit test. |

## 4. Monitoring System failure modes and safety requirements

| ID | Possible question | Suggested answer |
|---|---|---|
| Q29 | Explain stale online status, `F-MON-01`. | If timeout checks fail, a silent ADC can still appear ONLINE/HEALTHY. Staff may rely on an unavailable cabinet, delaying medication. `SR-MON-01` requires OFFLINE and UNKNOWN after 15 seconds without a valid message. T-MON-05 checks the timeout response through mocked storage calls. |
| Q30 | Why is reconnecting different from proving health, as in `F-MON-02`? | A message shows that communication has resumed; it does not prove the cabinet stayed healthy during the outage. `SR-MON-01` calls for fresh health information and synchronization. The code resets health on reconnection and tracks synchronization separately; a fresh health report may arrive before the completion marker. |
| Q31 | Explain invalid-message acceptance, `F-MON-03`. | Without validation, malformed fields or a negative quantity could replace useful monitoring data and lead to missed refills. `SR-MON-02` requires validation before state changes and rejection/logging of invalid messages. T-MON-01 checks negative-quantity rejection at the protocol layer; it does not test every malformed field. |
| Q32 | Explain wrong-cabinet attribution or duplicates, `F-MON-04`. | An incorrect cabinet ID can send staff to the wrong place; processing a retry twice can create misleading history. `SR-MON-02` requires attribution and at-most-once processing of each cabinet/event pair. The adapter supplies the cabinet ID, and HMS storage checks the pair for duplicates. |
| Q33 | Explain stale inventory replay, `F-MON-05`. | An old report could overwrite a newer stock value after an outage, making unavailable medicine look available. `SR-MON-03` addresses freshness. Storage rejects reports older than its stored timestamp; T-MON-02 checks that a report of 2 at 11:00 cannot replace 10 at 12:00. |
| Q34 | Explain a missing low-stock warning, `F-MON-06`. | If the threshold or alarm logic is wrong, staff may not schedule a refill before medication runs out. `SR-MON-03` requires appropriate low-stock behavior. With no supplied flag, the code treats 5 units or fewer as low. T-MON-03 checks alarm creation at 2 units. |
| Q35 | Explain premature alarm resolution, `F-MON-07`. | If acknowledging a fault also clears it, staff may assume a cabinet is repaired when it is not. `SR-MON-04` separates acknowledgment from resolution. T-MON-04 checks that acknowledgment is recorded without asking storage to resolve the alarm. Detailed ADC fault alarms are not currently forwarded by the live adapter. |
| Q36 | Explain unauthorized Monitoring actions, `F-MON-08`. | A missing login or role check could expose records or permit unqualified alarm acknowledgment. `SR-MON-05` requires authenticated, permitted actions and valid form submissions. The code checks roles at routes and alarm services. T-MON-06 checks nurse/technician permissions, not the whole web security requirement. |
| Q37 | Explain lost Monitoring history, `F-MON-09`. | If events are lost but the ADC believes delivery succeeded, incident evidence can disappear. `SR-MON-04` requires storage before success and an error when storage fails. The adapter withholds confirmation for handled receiver errors. Partial failures between separate database writes need additional checks; do not claim all storage failures are covered. |
| Q38 | Summarize your five Monitoring safety requirements. | `SR-MON-01`: honest connection/health and recovery status. `02`: validate, attribute and deduplicate messages. `03`: preserve fresh inventory and appropriate low-stock warnings. `04`: retain events/alarms and keep acknowledgment separate from resolution. `05`: protect pages and actions through authentication and authorization. |

## 5. Testing concepts and the choices in our plans

Basis: Week 10, slides 2-12 and 18-33; both group testing plans.

| ID | Possible question | Suggested answer |
|---|---|---|
| Q39 | Why did both parts choose branch coverage? | Our important decisions include allowing or denying an action, accepting or rejecting data, and detecting a timeout. Branch coverage aims to exercise the different outcomes of those decisions. It suits this decision-heavy code, although our six-test plans do not measure or demonstrate complete branch coverage. |
| Q40 | How is branch coverage different from statement coverage? | Statement coverage asks whether executable statements ran. Branch coverage asks whether decision outcomes were taken, such as both acceptance and rejection. Running a permitted operation can execute many statements while leaving its rejection behavior untested. |
| Q41 | Are all tests passing the same as full coverage? | No. Passing means the actual results matched expectations for the cases we ran. Coverage asks which code or decisions those cases exercised. We need a coverage measurement and further cases before claiming all branches were covered. |
| Q42 | What is a unit test in this project? | It targets a module or small piece of behavior with controlled inputs. T-ADC-02 calls `InventoryManager.addStock` and checks the resulting stock. T-MON-01 calls protocol validation. Some tests use real supporting objects, while mocks replace dependencies where useful. They do not require the two applications to be connected. |
| Q43 | What are integration, system and acceptance testing? | Integration testing checks joined modules or subsystems. System testing checks complete workflows through the whole application. Acceptance testing asks whether the customer's needs are met. Our unit tests and connected demo provide different evidence; they do not establish real hospital acceptance. |
| Q44 | What does “Traces to” mean, and why is it important? | It names the requirement or specification that supplies the reason for a test. T-ADC-02 traces to `FR-INV-05`, which requires successfully replenished units to be added to inventory. The link explains why 20 plus 5 should become 25 independently of what the code happens to do. |
| Q45 | Where should an expected result come from? | From the requirement or specification, before treating the implementation as correct. If we copy the actual output into the expected column, we can accidentally approve a bug. For example, a request for 21 from stock 20 should be rejected because of the stock rule. |
| Q46 | How is an observed result different from Pass/Fail? | The observed result records what actually happened, such as “rejected; stock stayed 20.” Pass/Fail records whether that matches the expectation. Writing only “Pass” gives no detail with which to check the conclusion. |
| Q47 | What makes a test reproducible? | State the starting data, actor, inputs, action and expected checks. “Test inventory” is too vague. “Medicine 001, stock 20, capacity 50, add 5, expect acceptance and stock 25” lets someone else repeat the case without asking its author. |
| Q48 | Which cases are normal, off-normal or boundary cases? | T-ADC-02 is normal. T-ADC-04's Fault mode and T-ADC-05's lost reply are off-normal. T-ADC-03 checks just beyond the stock boundary, requesting 21 when 20 exist. T-MON-01's negative stock is off-normal; T-MON-03 at quantity 2 is low stock but not exactly the threshold boundary. |
| Q49 | What extra boundary tests would you add first? | Around stock 20, try dispensing 19, 20 and 21. Around capacity 50, check additions ending at 49, 50 and 51. For HMS, test quantities 4, 5 and 6 and times just before, at and after 15 seconds. These are proposed additions to the six-case plans. |
| Q50 | How should you report a failed test, and what is a regression test? | Record the actual behavior, mark Fail, and identify the likely cause and next action. Once fixed, rerun the case and keep it in the regression set: tests repeated after changes to catch behavior that used to work. Week 10 recommends rerunning safety tests and past failures before merges and the demo. |

## 6. Explain every documented ADC test

Source: [ADC testing plan](../D3req/adc_deliverable3.md) and [six ADC tests](../ADC_simplified/test_adc.py).

| ID | Possible question | Suggested answer |
|---|---|---|
| Q51 | Walk through T-ADC-01: nurse permissions. | Create access control, authenticate nurse `12345`, and ask whether that session may dispense or replenish. Expected: dispense allowed, replenish denied. It traces to `SR-ADC-02`. It checks the permission decision, not a physical dispense or whether a denied replenishment attempt is audited. |
| Q52 | Walk through T-ADC-02: replenishment. | Create medicine `001` with stock 20 and capacity 50, then call `addStock` with 5. Expect success and stock 25, tracing to `FR-INV-05`. This records units already successfully replenished; the test does not exercise the hardware or whole controller workflow. |
| Q53 | Walk through T-ADC-03: insufficient stock. | Start medicine `001` at 20 and request removal of 21. Expect rejection and stock unchanged at 20. This supports the quantity-validation part of `SR-ADC-01`. It checks the invalid side immediately beyond the available-stock boundary. |
| Q54 | Walk through T-ADC-04: Fault mode. | Create mode management, enter Fault mode, then check dispensing and replenishment permissions. Expect both denied, tracing to `SR-ADC-03`. This tests mode restrictions; it does not prove that every real fault is detected or that detection meets a particular deadline. |
| Q55 | Walk through T-ADC-05: missing acknowledgment. | Configure `SimulatedHMS` to receive the next update but drop its acknowledgment. Send inventory quantity 18. Expect delivery to remain unconfirmed and one queued update, supporting `SR-ADC-04`. It tests retention after a lost reply; retry, deduplication and recovery need separate checks. |
| Q56 | Walk through T-ADC-06: activity logging. | Set the logger's user to nurse `12345`, log a successful two-unit dispense of medicine `001`, then inspect the entry. Check event type, user, medicine, quantity change `-2`, success and a nonempty timestamp. It supports `SR-ADC-05` but does not perform the dispense itself. |

## 7. Explain every documented Monitoring test

Source: Monitoring testing plan and [six Monitoring tests](<../project b/test_monitoring.py>).

| ID | Possible question | Suggested answer |
|---|---|---|
| Q57 | Walk through T-MON-01: invalid inventory message. | Build an inventory envelope with quantity `-5` and call `protocol.validate`. Expect `InvalidMessage`. The table traces to `FR-IS-01` and the message-validation specification; it also supports part of `SR-MON-02`. It checks rejection at validation, not the entire receiver's logging and unchanged-state behavior. |
| Q58 | Walk through T-MON-02: outdated inventory. | Use a temporary database. Store quantity 10 at 12:00, then try quantity 2 at 11:00. Expect the older update to be rejected and quantity to remain 10. This checks the stale-update rule linked to `FR-IS-01` and supports the freshness intent of `SR-MON-03`. |
| Q59 | Walk through T-MON-03: low stock. | Call inventory supervision with Ibuprofen quantity 2 and the default threshold 5. Mock storage accepts the inventory update. Check that the module asks to store a low-stock value and open one informational alarm. It traces to `FR-IS-05`; it does not prove a browser alarm appeared. |
| Q60 | Walk through T-MON-04: acknowledgment without resolution. | Simulate an authorized employee `103` acknowledging an active technical alarm using mocked permission/storage behavior. Expect an acknowledgment and history entry, with no resolution request. It traces to `FR-AM-06` and supports `SR-MON-04`. The authorization decision is controlled here and tested separately in T-MON-06. |
| Q61 | Walk through T-MON-05: communication timeout. | Supply an ONLINE/HEALTHY cabinet last seen 16 seconds before the test's current time. Since the timeout is 15 seconds, expect requests to mark it OFFLINE, set health UNKNOWN, require synchronization and record the outage. The test uses mock storage; a connected scenario checks the actual end-to-end state. |
| Q62 | Walk through T-MON-06: role permissions. | Check the `acknowledge_system_alarm` permission for nurse `101` and technician `103`. Expect denial for the nurse and permission for the technician, tracing to `NFR-SEC-02`. It supports the role part of `SR-MON-05`, without testing login, logout or all protected web actions. |

## 8. Stubs, drivers, USES and integration within each part

Basis: Week 10, slides 2-12; the integration paragraphs in the testing plans.

| ID | Possible question | Suggested answer |
|---|---|---|
| Q63 | What is the USES relation? | A module uses another when its correct behavior depends on a service supplied by that other module. The relation helps us choose integration order. For example, ADC workflow coordination relies on inventory, access, modes and communication, so those services should be checked before their combined workflow. |
| Q64 | What does bottom-up integration mean, and why did you choose it? | We start with lower-level services and progressively add the modules that depend on them. This helps locate foundational defects before the controller and UI obscure their source. Both testing plans choose bottom-up integration; it is a planned testing order, not proof that every historical development step followed it. |
| Q65 | What is a driver? Give one from your code. | A driver stands in for the caller and supplies inputs to the module under test. In T-ADC-02, the test method calls `addStock`, a call normally made by the controller after confirmed movement. The test is the driver; `InventoryManager` is the module under test. |
| Q66 | What is a stub? Give one from your code. | A stub stands in for a service the tested module calls. `SimulatedHMS` replaces the external HMS for ADC communication tests. It can return a controlled reply or withhold one. In T-ADC-05, `CommunicationLink` is real and the simulated receiver supplies the missing partner behavior. |
| Q67 | What order does your ADC integration plan describe? | Check inventory, logging and simulated hardware first; then add access control, mode management and communication. Add fault handling, then the controller and GUI. Test drivers call modules before their higher-level callers are present. The external HMS can remain stubbed while the ADC's own modules are joined. |
| Q68 | What order does your Monitoring integration plan describe? | Start with protocol, storage and authentication. Join inventory, alarms and health through `monitor.py`, then verify presentation through reporting and the web dashboard. Drivers supply ADC messages and mocks isolate dependencies where needed. The external ADC is not required to check this part on its own. |
| Q69 | Does bottom-up integration mean we cannot use any stubs? | No. It reduces the need to replace internal lower-level modules as we join real dependencies. An external partner may still be unavailable, so a stub remains useful. Our ADC can use real inventory and logging while `SimulatedHMS` supplies controlled external replies. |
| Q70 | How would top-down integration differ? | We would start with a controller or runnable application skeleton and replace missing services with stubs, then substitute real modules progressively. It gives an early overall workflow, but lower-level defects can remain hidden behind simplified replies. Bottom-up finds those defects earlier but produces a complete workflow later. |
| Q71 | Why avoid connecting everything in one big step? | If many modules are connected together and a scenario fails, many interfaces could be responsible. Incremental integration adds and checks a small amount at a time, making defects easier to locate. We still need complete boundary tests after the smaller pieces pass. |
| Q72 | How could both parts pass their own tests but fail when connected? | Each may have been tested against a different assumed partner. Our ADC and HMS expected different envelopes and status values. Week 10 recommends a shared interface stub based on the agreed message contract, with the same checks later applied to the real implementation. |

## 9. Integration of ADC and Monitoring

Basis: group Integration Report; Week 11, slides 40-56; [integration documentation](README.md).

| ID | Possible question | Suggested answer |
|---|---|---|
| Q73 | How exactly are the two applications connected? | `IntegrationSession` creates the real HMS application and receiver, gives that receiver to `MonitoringAdapter`, and supplies the adapter to the ADC controller. ADC messages pass through `CommunicationLink` to the adapter and then to `MonitoringSystem.receive`. The browser displays that same HMS instance's stored information. |
| Q74 | Are ADC-to-HMS messages sent over HTTP? | No. Both parts run in one Python process, and the adapter calls the receiver directly. HTTP is used between the browser and the HMS web server. The adapter's disconnect control pauses message delivery so we can test communication loss without stopping either application. |
| Q75 | What information crosses the interface, and in which direction? | ADC sends inventory totals, mode and health information, heartbeats and synchronization markers. HMS acceptance leads the adapter to return a matching acknowledgment to ADC. This connection does not send HMS commands to dispense medication, and does not forward detailed ADC alarms or staff audit records. |
| Q76 | What is the message-format mismatch, and how is it resolved? | ADC uses `id`, `type` and `payload`. HMS requires `adc_id`, `event_id`, `type`, `timestamp` and `data`. The adapter preserves the message ID as `event_id`, adds cabinet/time information, converts the payload and translates status values. It returns replies in the form ADC expects. |
| Q77 | Why use an adapter instead of changing every module? | It puts the translation in one place while allowing both parts to keep their existing public interfaces. A field or status-mapping change is easier to locate and test there. The adapter handles translation; stock decisions remain in ADC and validation/storage remain in HMS. |
| Q78 | Does an inventory report contain the amount dispensed or the remaining stock? | It contains the remaining total. Dispensing 2 from 20 reports quantity 18. The adapter also converts `medicationId` to `medication`; the live dashboard therefore shows ID `001`, corresponding to Ibuprofen. The local dispense audit records a change of `-2`, which is a different meaning. |
| Q79 | What is an acknowledgment, and when can an update leave the queue? | It confirms acceptance of a particular message. `CommunicationLink` removes an update only when the reply has the expected `ack` type and matching message ID. No reply, a wrong type or an unrelated ID leaves the update queued. Acknowledgment is not confirmation of another physical dispense. |
| Q80 | Why do you need a complete startup snapshot? | Change reports only describe medicines that have changed. A new HMS instance would otherwise lack unchanged medicines or inherit simulated values. The session disables seeded cabinets and requests current inventory, mode and health from the real ADC before treating the starting data as synchronized. |
| Q81 | What happens during recovery, and what does `sync_complete` mean? | The ADC retries unconfirmed updates and the session requests a fresh snapshot. `reportSnapshot` sends the completion marker only after earlier data updates have been confirmed. HMS uses the marker to clear synchronization pending. Health and connection are separate fields and may update before that marker. |
| Q82 | Why do both applications need a shared launcher? | Each was originally able to run its own interface indefinitely. Starting them sequentially could block the second. The launcher keeps the ADC's Tkinter interface on the main thread, runs the web server in the background and coordinates shutdown so both remain usable. This is the lifecycle decision described in our report. |
| Q83 | What integration order and responsibilities does the report propose? | First check each part with its simulated partner. Replace the partners with the adapter, starting with heartbeats, then startup data, dispensing and restocking. Freeze the contract and test failures/recovery. The ADC team handles adapter/launcher/outgoing reports; HMS checks receipt/display; both review the interface and boundary tests. |
| Q84 | What do IT-01 to IT-04 mean in your report? | The report names these labels but does not define their inputs and expected results. The rehearsal below proposes four concrete cases for our implemented scope. Week 11's sample IT-02 forwards an alarm; our current adapter does not do that. We should agree and document our own cases rather than claim the lecture's examples all work unchanged. |

### Interface facts to remember

| Item | Current meaning |
|---|---|
| Cabinet | `ADC-LIVE-01` by default |
| Medicine example | ADC ID `001` is Ibuprofen; HMS currently displays the ID |
| Inventory quantity | Nonnegative whole simulated units remaining, not a dose or a transaction delta |
| Retry identity | Original message ID and first-attempt timestamp are preserved |
| Health mapping | Fault -> FAULT; Maintenance -> MAINTENANCE; Normal -> HEALTHY or DEGRADED |
| HMS connection age | Measured from receipt of valid messages, using HMS time |
| Snapshot freshness | HMS compares normalized report timestamps with the stored inventory timestamp |
| Unsupported detailed reports | ADC alarms and staff audits remain local |

## 10. Boundary “what if” questions

Use this answer pattern: **what happens on ADC -> what happens on HMS -> which interface/module is involved -> which hazard or safety requirement matters -> what test would check it**. Proposed tests below are suggestions unless identified as existing checks.

### Week 11, slide 55: “The Demo Boundary Question”

These are the five prompts on that slide, with their matching answers in the table below. Prioritize these when rehearsing the boundary segment.

| Lecture prompt | Where to practice | Key point for our implementation |
|---|---|---|
| “The other team changes the format tomorrow - what breaks?” | Q85 | Name the adapter translation and HMS validator, check both sides, and rerun boundary tests. A message-version field/check would be an improvement; it is not currently implemented. |
| “Show me what happens if I pull the cable.” | Q86 and the live rehearsal | Demonstrate **Disconnect HMS**. Both parts communicate through local function calls, so unplugging a network cable would not interrupt this connection. Show retained updates, OFFLINE/UNKNOWN, and recovery. |
| “The Monitor shows a dispense the ADC has no record of. Who's wrong?” | Q98 | Compare cabinet IDs, message/event IDs, timestamps and the two records before deciding. Our integrated HMS receives stock snapshots, not the detailed ADC dispense audit, so first check what the displayed entry actually means. |
| “Your timeout is 2 seconds. Why 2?” | Q97 | Explain the real configured value and its assumption. Our HMS offline threshold is **15 seconds**, based on three expected five-second heartbeat intervals. The lecture's two seconds is an example. |
| “Which modules change if we add a second cabinet?” | Q96 | Identify launcher/session composition and a distinct adapter/cabinet ID. HMS already stores data by cabinet ID. Test that updates and outages remain associated with the correct cabinet. |

The lecture asks for a version check when discussing changed formats. Our current checks validate message structure and supported values; they cannot identify an explicit protocol version. Describe adding a version field and rejecting unsupported versions as **proposed work**, not an existing safeguard.

| ID | Possible question | Suggested answer |
|---|---|---|
| Q85 | The other team changes the message format tomorrow. What breaks? | The adapter translation and HMS protocol validator must agree on fields and meanings. A rejected update gets no valid ACK and remains queued; a plausible but misinterpreted value is also a risk. Review both sides against the contract and rerun the boundary cases under `SR-MON-02`. We have no version field/check; adding one is a proposed improvement. |
| Q86 | Show what happens if the cable is pulled or delivery is interrupted. | Use **Disconnect HMS** to interrupt this local adapter connection; a physical network cable is not in its path. Permitted ADC work continues and reports stay queued. HMS becomes OFFLINE/UNKNOWN after its timeout and retains old stock. Show both sides, then restore delivery and verify synchronization. This checks `CommunicationLink`, Cabinet Health and the adapter under `SR-ADC-04`/`SR-MON-01`. |
| Q87 | HMS receives a stock update, but its acknowledgment is lost. What happens? | ADC cannot know it was accepted, so the report stays queued even though HMS may already show the new stock. The retry carries the same event ID and timestamp; HMS recognizes the duplicate and the adapter can confirm it. This supports `SR-MON-02`. Existing connection tests check that history is not duplicated and stock is not dispensed again. |
| Q88 | What if the acknowledgment has the wrong message ID? | ADC keeps the update because `CommunicationLink` checks both type and ID. HMS may already have accepted the report, so both sides need checking. A later valid retry can clear the queue without another physical operation. This supports `SR-ADC-04`; existing connection tests cover incorrect replies. |
| Q89 | An old quantity of 20 arrives after a newer quantity of 18. Which wins? | HMS storage rejects an older timestamp, so 18 remains current. ADC's actual stock is unaffected by this report replay. The adapter must preserve the original timestamp on retries. This addresses `F-MON-05`/`SR-MON-03`; T-MON-02 and a connection test check older inventory reports. Equal timestamps are a separate boundary case. |
| Q90 | What if a report contains a negative stock quantity? | A malformed report should not change HMS inventory or the ADC's local stock. HMS protocol validation rejects it, and the adapter does not return success. This addresses `F-MON-03`/`SR-MON-02`. T-MON-01 checks validation and the connection tests check rejection without a stock change. Retrying unchanged bad data does not repair it. |
| Q91 | Could ADC show HMS unavailable while HMS still shows the ADC online? | Yes. If heartbeat replies are lost but ADC messages still reach HMS, ADC counts missed replies while HMS sees valid arrivals. The two labels describe different observations. `CommunicationLink` and Cabinet Health should keep those meanings explicit under `SR-ADC-04`/`SR-MON-01`. An existing connection test withholds replies and checks this asymmetry. |
| Q92 | What if a medicine has had no recent dispense or restock? | It must still appear in the startup/recovery snapshot. Otherwise HMS could have incomplete inventory while ADC correctly stores the medicine. `reportSnapshot` and the session address this `F-MON-05`/`SR-MON-03` risk. Test startup with several medicines and verify all appear without requiring a movement first. |
| Q93 | What if an update fails during synchronization? | The report remains unconfirmed, so ADC should retain it and avoid announcing a completed fresh snapshot. HMS may show some updated data while synchronization remains pending. The session retries recovery work; an old queued completion marker must not cancel that request. Existing connection tests check this recovery issue, relevant to `SR-ADC-04` and `SR-MON-01`. |
| Q94 | What if a user tries to dispense more than the stock, or restock beyond capacity? | ADC rejects the operation before confirmed movement and keeps stock unchanged. HMS should receive no invented stock change. The controller and inventory manager enforce this command-validity behavior under `SR-ADC-01`. Test the limit and one unit beyond it, checking local stock, reporting and the denial record. |
| Q95 | What if one team starts treating quantity as milligrams instead of units? | Values could look valid but mean the wrong amount on HMS, even if ADC's local stock is correct. The inventory contract, adapter and both validation rules would need an agreed change. This relates to `F-ADC-04`/`F-MON-03`. Define the units and test a known amount end to end; our current values are whole simulated units. |
| Q96 | Which modules change if we add a second cabinet? | The launcher/session needs to compose another controller/adapter with a distinct cabinet ID. Each ADC keeps its own stock; HMS storage and reporting already identify cabinets by ID. Review the overview/display for both. Under `F-MON-04`/`SR-MON-02`, test independent updates, overlapping event IDs across cabinets, and one cabinet failing while the other remains available. |
| Q97 | “Your timeout is 2 seconds. Why 2?” What is our actual setting and justification? | Our HMS offline timeout is **15 seconds**, configured in `project b/cabinet_health.py`, corresponding to three expected five-second heartbeat intervals. Two seconds is the lecture example. ADC separately has a one-second heartbeat-reply window and counts three missed replies. Explain the documented demo assumption, then test just before, at and after 15 seconds under `SR-MON-01`; this is not a proven real-world timing guarantee. |
| Q98 | The Monitor shows a dispense the ADC has no record of. Who is wrong? | We cannot decide from the display alone. Our live HMS gets stock totals, not detailed dispense audits: an inventory change is not itself a dispense record. Compare cabinet ID, outgoing message ID/HMS event ID, timestamps and local activity against stored HMS history. Inspect translation and duplicate handling under `SR-MON-02`, then reproduce the mismatch and retain a regression test. |

For timing follow-ups, remember that HMS measures connection age from message arrival on its own clock. Inventory ordering still uses report timestamps; separate machines would need an explicit clock agreement. Test clock differences and delayed/out-of-order reports rather than assuming comparable timestamps.

## 11. Retrospective and planning decisions

Basis: the group's Integration Report and Week 11, slides 42 and 49-54. The report describes one format mismatch and two integration risks; do not invent a crash or incident to make the story sound stronger.

| ID | Possible question | Suggested answer |
|---|---|---|
| Q99 | What was the message-format problem, its root cause and the improvement? | The parts expected different envelopes, inventory field names and status values. The root cause was developing against separate simulated partners without one shared message contract. The adapter translates the formats. Next time, agree on fields and meanings early, assign an interface owner and share the same contract checks. |
| Q100 | What was the startup risk, its root cause and the improvement? | Sequentially starting two standalone interfaces could leave one waiting for the other to close. The root cause was not agreeing on the combined program lifecycle. The shared launcher coordinates both interfaces and shutdown. Next time, establish a tiny connected heartbeat application early and test responsiveness and clean exit. |
| Q101 | What was the startup/recovery-data risk, its root cause and the improvement? | ADC sent changes, while standalone HMS could start with simulated data. Unchanged medicines could be missing or stale. The root cause was an undefined agreement on stock ownership and synchronization. We disable seeded cabinets and send full snapshots. Next time, define startup, replay and completion rules in the original contract. |
| Q102 | What is the difference between a symptom and a root cause? | “The dashboard showed nothing” is a symptom. “The receiver expected `data`, but the sender supplied `payload`, because we never agreed one envelope” identifies a technical and process cause. A useful retrospective follows the evidence far enough to suggest a change that prevents recurrence. |
| Q103 | Why is “we should communicate better” too vague? | It does not say what agreement was missing, who maintains it, or how we notice disagreement. A stronger change is one written message table covering fields, units, reply rules and timing, with a named owner, shared examples and boundary tests rerun after any agreed change. |
| Q104 | What does freezing the interface mean, and why not keep changing it during integration? | After the first successful end-to-end check, both teams treat the message contract as stable. A necessary change is reviewed together and followed by rerunning boundary tests. This reduces surprises while the combined behavior is being checked. The report proposes this process; do not claim a formal approval history we did not record. |

## 12. Explaining the code and showing the demo

These answers stay at module/workflow level. You should be able to locate the relevant file without explaining library internals.

| ID | Possible question | Suggested answer |
|---|---|---|
| Q105 | Walk through one successful dispense. | The UI sends medicine and quantity to the controller. It checks faults, role, mode, stock and closure, then asks simulated hardware to perform the operation. It validates the returned identity/quantity, records confirmed movement, logs the result and reports remaining inventory to HMS. A valid ACK clears the report from the queue. |
| Q106 | How is restocking different from dispensing? | It uses the same coordinated transfer workflow, but adds confirmed units instead of removing them. The role must permit replenishment, and the resulting stock must stay within capacity. A pharmacist can replenish; a nurse cannot. After success, HMS receives the new total through the same inventory interface. |
| Q107 | If an operation reports failure, does stock always stay unchanged? | No. A rejected request or zero movement leaves it unchanged, but partial confirmed movement must be recorded. In the simulation, a request for 2 with a partial outcome confirms 1, so stock changes by 1 while the operation reports incomplete and a fault is handled. HMS receives that actual remaining total. |
| Q108 | Why are permission and mode checks in the controller as well as the UI? | A disabled button helps staff, but the operation still needs protection when called directly. The controller checks both the authenticated role and allowed mode before coordinating the transfer. Access control owns role permissions; mode management owns operating-state restrictions. This keeps UI behavior from being the sole safeguard. |
| Q109 | What happens when a medicine is registered? | An authorized pharmacist/tester supplies a unique numeric ID and nonempty name. The controller checks mode, safety and available slots, provisions a simulated compartment and creates a zero-stock record. Registration does not add units; replenishment does. The current fixture has nine medicines in a ten-slot cabinet, leaving one slot available. |
| Q110 | What does the event log record, and why keep it separate from communication traffic? | Activity records identify the user, medicine, change, result and time where applicable. Traffic records show messages, attempts and replies for diagnosis. They answer different questions: what operation occurred versus what was delivered. In the integrated run, detailed staff audit records remain local rather than appearing as full HMS dispense history. |
| Q111 | What survives a restart? | ADC inventory, registrations, waiting messages and local logs are held in memory and reset. HMS uses SQLite, but the default integrated launch creates a fresh database for each run. That makes the demo repeatable; it does not provide durable recovery of the ADC's in-memory queue or establish a long-term retention guarantee. |
| Q112 | How would a walkthrough or inspection help beyond running tests? | A walkthrough explains the design to others to find errors. An inspection uses a checklist and assigned roles to examine the code without executing it. We could compare timeout constants, state restrictions and requirement links against the document. Tests are still needed for actual timing, display behavior and joined workflows. |
| Q113 | What have the current checks actually demonstrated? | On November 30, 2026, the six ADC tests, six Monitoring tests and 18 integration connection tests passed. The connection checks include snapshots, stock changes, partial movement, failures, duplicates and recovery. These are selected checks, not a complete coverage measurement. This preparation run did not rerun the live GUI/timer suite. |
| Q114 | What should you show live to support the integration bonus? | Trigger a real dispense and show the corresponding stock change in HMS. Then interrupt delivery, explain ADC's queued updates and HMS's OFFLINE/UNKNOWN state, restore delivery and show matching stock with no waiting updates. Explain the implemented scope. Run the four-step rehearsal below with both interfaces visible. |

### Module map for “where does that happen?” questions

| Responsibility | Code to point to |
|---|---|
| Coordinate dispensing, restocking, registration and snapshot reports | [ADC controller](../ADC_simplified/adc_controller.py) |
| Authenticate and decide role permissions | [ADC access control](../ADC_simplified/access_control.py) |
| Validate stock changes and own current ADC inventory | [ADC inventory manager](../ADC_simplified/inventory_manager.py) |
| Simulate movement and cabinet closure | [ADC hardware interface](../ADC_simplified/hardware_interface.py) |
| Restrict actions by operating mode and handle faults | [Mode manager](../ADC_simplified/mode_manager.py), [fault handler](../ADC_simplified/fault_handler.py) |
| Retain reports, check ACKs, retry and detect missed replies | [Communication link](../ADC_simplified/communication_link.py) |
| Translate the boundary contract | [Integration adapter](adapter.py) |
| Build connected objects and coordinate startup/recovery | [Integration session](session.py) |
| Run both interfaces and coordinate shutdown | [Shared launcher](run.py) |
| Validate and dispatch accepted ADC information | [HMS protocol](<../project b/protocol.py>), [HMS monitor](<../project b/monitor.py>) |
| Track availability and health | [HMS cabinet health](<../project b/cabinet_health.py>) |
| Track inventory warnings and alarm lifecycle | [HMS inventory supervision](<../project b/inventory_supervision.py>), [HMS alarm management](<../project b/alarm_management.py>) |
| Store inventory, events and alarms | [HMS storage](<../project b/storage.py>) |
| Protect web routes and display reports | [HMS application](<../project b/app.py>), [HMS reporting](<../project b/reporting.py>) |

### Four-step live rehearsal

These are **suggested definitions** for the report's otherwise undefined IT-01 to IT-04 labels. They adapt the lecture's examples to our implemented scope. Agree on the labels before using them in the final report; the lecture's alarm-forwarding example is not implemented by this adapter.

Start with a fresh integrated run. Open `http://127.0.0.1:5000/login`; use ADC Tester `99999` and HMS Technician `103`, PIN `3333`. Open cabinet `ADC-LIVE-01`. Medicine `001` starts at 20.

| Suggested case | Action | Expected ADC evidence | Expected HMS evidence | Safety link |
|---|---|---|---|---|
| IT-01: normal dispense | Dispense 2 of medicine `001` and confirm. | Stock 20 -> 18; successful local activity record. | Medicine `001` becomes 18 after refresh. | `SR-ADC-01`, `SR-ADC-05`, `SR-MON-02` |
| IT-02: normal restock | Add 2 and confirm. | Stock 18 -> 20. | Medicine `001` returns to 20. | `FR-INV-05`, `SR-MON-03` |
| IT-03: delivery interruption | In Test controls, disconnect HMS. Wait about 20 seconds and refresh. Then dispense 1. | HMS becomes Unavailable; local stock becomes 19; Show waiting messages displays retained reports. | Cabinet becomes OFFLINE/UNKNOWN; quantity remains at its last received value, 20. | `SR-ADC-04`, `SR-MON-01` |
| IT-04: recovery | Restore HMS; allow heartbeat, retries/snapshot and dashboard refresh. | Waiting queue clears after matching ACKs; local stock stays 19. | ONLINE, fresh health, quantity 19 and synchronization pending cleared. Replayed IDs do not add duplicate history rows. | `SR-ADC-04`, `SR-MON-01`, `SR-MON-02`, `SR-MON-03` |

The intermediate quantity is **19** because this rehearsal restocks to 20 before the outage. A sequence that dispenses 2 and then 1 without restocking ends at **17**.

If the dashboard has not changed yet, check its five-second refresh and the actual status/traffic before assuming delivery failed. A communication ACK confirms a report; it does not repeat medication movement.

### Commands for rehearsal and the selected checks

From the repository root, using Python 3.11 or newer with Tkinter:

```powershell
# One-time setup if the integration environment is missing.
python integration/setup.py

# Start both applications after setup.
python integration/run.py

# The two documented six-test plans.
.\integration\.venv\Scripts\python.exe -B ADC_simplified/test_adc.py -v
.\integration\.venv\Scripts\python.exe -B "project b/test_monitoring.py"

# The 18 connection checks rerun while preparing this guide.
.\integration\.venv\Scripts\python.exe -B -m unittest discover -s integration/tests -p test_connection.py -v
```

The actual launcher requires setup to have been completed; it does not install missing packages during startup. Some older README text describes automatic first-run setup. Follow the commands above and the current integration code.

## 13. Optional ethics and accessibility background

**Lower demo priority:** the assignment places the ethics reflection in the submission only. The answers here are candidate explanations based on the code and lectures; the draft's ethics section is still blank.

| ID | Possible question | Suggested answer |
|---|---|---|
| Q115 | What stakeholder conflict could you discuss for this system? | Nurses want quick access; pharmacy and patients need safeguards against incorrect access or quantities. Our role, stock, mode and safety checks add effort but protect patients. A reflection could explain that tradeoff using the course's public-welfare lens, while acknowledging the cost to staff. The code has no special emergency override to claim. |
| Q116 | How do accountability and staff privacy conflict? | An audit trail supports investigations, but detailed employee records can expose staff activity. Our records associate relevant actions with employee IDs, and roles restrict access. A reflection should justify which fields are necessary and identify appropriate access and retention policies as further work. Do not claim privacy compliance or a central staff audit feed that we have not established. |
| Q117 | How is equitable treatment different from resolving a stakeholder conflict? | A conflict involves competing interests we already recognized. Equity asks whom the design overlooked. A colour-blind, tired or unfamiliar staff member might miss information even though the software behaves as designed. We should identify a concrete barrier and accommodation rather than just say the interface is user-friendly. |
| Q118 | What accessibility support exists, and what could be improved? | HMS uses written statuses such as ONLINE/OFFLINE, UNKNOWN, Active/Resolved and YES/No, so these values do not depend on colour alone. Further work could check text sizes, keyboard use and alarm comprehension with varied users. We have not demonstrated complete accessibility or every redundant alarm channel described in the lectures. |
| Q119 | What makes an error message helpful under pressure? | Week 11 recommends state, consequence and action. A proposed cabinet message is “Cabinet fault. Dispensing is blocked. Ask a technician to inspect the cabinet.” This explains the problem and next step more clearly than an unexplained code. Treat this wording as a proposed improvement unless shown in the current UI. |
| Q120 | Why is honest reporting part of software ethics? | A false safety or testing claim can encourage trust the evidence does not justify. We should report actual failures, distinguish proposed safeguards from implemented ones, and explain the limits of simulated hardware and partial integration. This connects the course's public-welfare emphasis to how we document and present the system. |

## Sources and how this guide uses them

All sources are local project files. Page numbers below are PDF page positions, including checklist/cover pages.

| Source | Used for |
|---|---|
| [Requested group document](../D3req/deliverable-3-3k04.pdf) | Primary account of our work: ADC FMEA/SRs pp. 5-8; HMS FMEA/SRs pp. 8-11; testing plans pp. 11-14; integration and retrospective pp. 15-16. |
| [Other group-report version](../D3req/Deliverable3_3K04.pdf) | Cross-checking FMEA, Monitoring tests and integration text; identifying its unfinished ADC testing table and other draft sections. |
| [Deliverable 3 instructions](../D3req/deliverable-3.pdf) | Required content, independent per-part testing, whole-team expectations, live bonus and the submission-only ethics scope. |
| [Demo rubric](<../D3req/Deliverable 3 - Demo - SFWRENG 3K04_Software Development - MECHTRON 3K04 - McMaster University.pdf>) | The six assessed demo areas, their marks and the requirements for a strong boundary answer. |
| [Submission rubric](<../D3req/Deliverable 3 - Submission - SFWRENG 3K04_Software Development - MECHTRON 3K04 - McMaster University.pdf>) | Required traceability, observed results, linked safety requirements, retrospective and assumptions/decisions. |
| [Bonus rubric](<../D3req/Deliverable 3 - BONUS - SFWRENG 3K04_Software Development - MECHTRON 3K04 - McMaster University.pdf>) | Live end-to-end and off-normal evidence, plus an accurate explanation of integration scope. |
| [Week 10 slides](<../D3req/Week 10.pdf>) | Testing levels, stubs/drivers and USES pp. 2-12; verification, documentation and regression pp. 18-33; stakeholder conflicts and ethics pp. 36-51. |
| [Week 11 slides](<../D3req/Week 11.pdf>) | Equity/accessibility pp. 4-18; inspections and FMEA quality pp. 21-37; message contracts, boundary tests and retrospective pp. 40-56. |
| [ADC testing plan](../D3req/adc_deliverable3.md), [ADC tests](../ADC_simplified/test_adc.py), [Monitoring tests](<../project b/test_monitoring.py>) | Exact inputs, assertions, test scaffolding and limits of the twelve documented unit tests. |
| [Integration notes](README.md), [assumptions](assumptions.md), [connection tests](tests/test_connection.py) and the module map above | Checking the answers against current code, separating actual behavior from plans and avoiding stale README claims. |

## Using this as a group

Ask questions in a mixed order and choose the respondent instead of letting the same person volunteer. Give the answer in roughly 30-60 seconds: explain the concept, use our system as the example, and point to the relevant requirement or evidence. For boundary questions, finish with the test you would run. If a detail is not documented or implemented, say so and explain the next concrete step.
