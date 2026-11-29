# ADC and HMS integration

## Run and use the program

Use Python 3.11 or newer with Tkinter. From the repository root, run setup once:

```powershell
python integration/setup.py
```

Setup creates the environment and installs the required packages. It needs
internet access. Run it again if `project b/requirements.txt` changes.

Then start the program:

```powershell
python integration/run.py
```

After setup, you can also open `integration/run.py` in your IDE and press Run.
It uses the project environment automatically. Startup does not install packages.

Open **http://127.0.0.1:5000/login** in your browser.

| Application | Login |
|---|---|
| ADC | Tester ID `99999` |
| HMS dashboard | Technician ID `103`, PIN `3333` |

In the ADC, select a medicine and enter a quantity. Use **Dispense** or
**Add stock** and confirm. In HMS, open cabinet **ADC-LIVE-01** to see updates.
The dashboard refreshes every five seconds. Medicine `001` is Ibuprofen.

Close the ADC window to stop both applications. Restarting resets ADC stock.

## Use it for the demo

**Normal operation**

1. Show Ibuprofen starting at 20 units in both applications.
2. Dispense 2 units in the ADC. Show both quantities becoming 18.
3. Add 2 units. Show both returning to 20.

**Communication failure and recovery**

1. Open **Test controls** in the ADC and click **Disconnect HMS**.
2. Wait about 20 seconds. HMS should show **OFFLINE / UNKNOWN**. The ADC
   should show HMS **Unavailable**.
3. Dispense 1 unit. ADC stock changes while HMS keeps its old quantity.
   Open **HMS messages**, then **Show waiting messages**, to show the queued update.
4. Click **Restore HMS**. Allow the next heartbeat and dashboard refresh.
   Show matching quantities, an empty waiting queue and **ONLINE / HEALTHY**.

Disconnection pauses delivery through the adapter. Both applications keep running.
The ADC retains updates and sends them after communication recovers.

## What changed for integration

### run.py

Provides one entry point for both applications. It creates an `IntegrationSession`,
opens the existing ADC window with the session's controller, and starts a web
server using the session's HMS application. Both interfaces therefore use the
connected objects created by the session.

The ADC window runs on the main thread. The web server runs in the background so
browser requests can be handled while the ADC window stays responsive. The browser
uses HTTP to load HMS pages. ADC messages reach HMS through direct Python calls
inside the same process.

It schedules `session.poll_monitoring()` every 100 milliseconds. The ADC window
separately schedules the controller's heartbeat and retry work. Closing the ADC
window stops the web server and releases its port. Cleanup of closed GUI objects
also runs on the main thread to avoid Tkinter errors.

### session.py

Builds the connection between the applications. It creates HMS, gets its Monitoring
object, and gives that object to the adapter. It then gives the adapter to the ADC
controller as its receiver. The adapter uses the same HMS instance as the dashboard,
so accepted updates appear in the browser.

It requests a complete inventory and health snapshot at startup. This gives HMS
information about every medicine before any dispensing takes place. During normal
operation, individual ADC updates go directly through the adapter.

`poll_monitoring()` keeps checking for communication loss, including while the
adapter is disconnected. HMS can therefore mark the cabinet offline after its
15-second timeout. When delivery resumes, the session requests current stock,
mode and health. It clears the adapter's synchronization request only after that
snapshot is confirmed. Failed snapshot attempts can be tried again after the
configured retry interval.

The session chooses a fresh HMS database for each default launch. It also stores
the shared objects and timing settings. Stock and the waiting message queue remain
owned by the ADC.

### adapter.py

Replaces the mock HMS receiver used by the ADC. The two applications expect
different message formats, so the adapter translates between them.

| ADC information | Conversion for HMS |
|---|---|
| Message `id` | Preserved as `event_id` |
| `payload` | Converted into `data` |
| `medicationId` | Renamed to `medication` |
| Stock quantity | Sent as the total remaining quantity |
| Cabinet and time | Adds `adc_id` and the first-attempt timestamp |

It also combines ADC mode and health into HMS's status values. Fault mode becomes
FAULT, Maintenance becomes MAINTENANCE, and Normal mode becomes HEALTHY or DEGRADED
according to the ADC's health.

`receive()` converts the message and calls `MonitoringSystem.receive()`. If HMS
accepts it, the adapter returns an `ack` or `heartbeat_ack` with the original
message ID. Rejected messages and handled delivery errors receive no successful
confirmation. Unconfirmed data updates stay queued for retry. Missing heartbeat
replies are counted separately by the ADC's communication module.

The existing Test controls call matching methods on this adapter. Disconnect
pauses delivery. Other controls can drop one message, withhold its reply, or return
an invalid reply. These failures affect the actual connection while HMS keeps
running and detects missing communication itself.

Temporary message copies keep contents and timestamps consistent across retries.
HMS uses the preserved ID to detect duplicates. A lost reply can therefore cause
a repeated report without another dispense or duplicate history entry. The adapter
also keeps received-message history for diagnostics. These copies are held in
memory. The ADC owns the waiting queue, and HMS owns its stored monitoring data.

### HMS changes in project b

Only `app.py` needed a source change for the connection. Previously, `create_app()`
always called `demo.seed()` and loaded simulated cabinets and starting records.
It now accepts `seed_demo`, which controls that call. The session passes `False`
so the integrated dashboard starts with information from the connected ADC.
The default stays `True` for the original standalone HMS demo.

The session also uses the existing `start_simulator=False` option to stop periodic
messages from simulated cabinets. This option was already available. It gets the
real receiver through the existing `app.monitor` reference.

HMS continues to use its existing message validation, duplicate checks and database
operations. Its existing timeout logic changes a disconnected cabinet to OFFLINE
with UNKNOWN health. Inventory reports can also trigger HMS's own low-stock
warnings. These behaviours are reused through the adapter.

### ADC changes in ADC_simplified

**adc_controller.py**

The constructor now accepts `transport`. The session passes in the adapter, which
is used by CommunicationLink to deliver messages. Starting the ADC separately still
creates its original mock HMS by default.

The constructor also accepts `report_types`. `_sendUpdate()` checks that selection
before forwarding an update. Inventory, mode and health messages use this path.
Detailed alarms and staff audit records stay local in the integrated run, so they
do not build up as unsupported messages in the waiting queue.

The existing dispense and restock workflows already sent stock updates. Those
updates now reach the adapter after the ADC records confirmed movement. For example,
dispensing 2 from stock of 20 produces an inventory report containing 18.

The new `reportSnapshot()` sends all current stock, mode and health information.
It is used at startup and after communication recovers. It sends `sync_complete`
only after earlier queued updates have been accepted. This reporting operation
works without an ADC GUI login, while user-facing inventory queries retain their
existing permission checks.

**communication_link.py**

Its accepted message types now include `sync_complete`, which HMS already
understands. The message tells HMS that synchronization has finished and allows
the dashboard to clear its synchronization-pending notice.

The existing queue, acknowledgment checks, retries and heartbeat handling are
reused. Missing or incorrect replies keep updates queued. Receiving confirmation
with the matching type and message ID removes them. A missing reply does not undo
confirmed stock movement, and resending
an inventory report does not perform the physical operation again.

The connection covers inventory, mode, health and communication status. Stock
changes still depend on confirmed movement and the ADC's existing safety checks.
