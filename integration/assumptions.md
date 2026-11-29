# Assumptions and Decisions

These entries cover new assumptions and decisions made for the D3 integration.

## External Communication

1. Both parts are assumed to keep their existing message formats. We use an adapter to convert ADC messages and HMS replies. This lets the connection use the existing receiver and communication module.

## Medication Inventory

1. The ADC's medicine IDs are assumed to identify the same medicines on both sides of the connection. The adapter places each ADC ID in the HMS `medication` field. HMS therefore displays the ADC medicine ID and stores updates under that reference.

2. HMS may start without current stock information for the connected ADC. Its information may also become outdated during a communication break. We send full inventory and health reports at startup and after recovery. We mark synchronization complete after the reports and earlier waiting updates have been accepted.

## Operational Mode Management

1. The existing HMS status field is assumed to be enough for showing ADC mode and health during the demo. The adapter gives Fault mode priority, followed by Maintenance. In Normal mode, it reports HEALTHY or DEGRADED based on ADC health. This keeps the existing HMS display format.

## Environmental

1. The demo is assumed to run both parts on one computer. We use one Python process and direct function calls between the ADC and HMS. The HMS web server runs in the background while the ADC window stays on the main path. Work that updates or closes the ADC window stays on that path.

2. A clean start is assumed to be acceptable for each demo run. We create a new HMS database file for each default launch. This keeps records from earlier runs separate from the current demo's starting stock.
