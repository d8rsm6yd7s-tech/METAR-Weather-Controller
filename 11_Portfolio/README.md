# METAR Controller case study

## Brief

Build an expandable home aviation-weather map with an initial two banks of 25 addressable pixels, a local interface and a learning path for its recipient. Provide a usable demonstration and independent handoff before the physical board arrives.

## Engineering decisions

| Decision | Reason |
| --- | --- |
| Sparkle Motion 6100 with WS2812B | The manufacturer exposes level-shifted outputs suited to 5 V pixel data. Bank A uses GPIO21, B GPIO22, C GPIO19 and D GPIO23. |
| External regulated 5 V with protected branches | Two independent branches simplify diagnosis and keep a branch failure from depending on the software brightness limit. The drawings and real ratings govern assembly. |
| Preserve Rev D geometry and use a generic lid | Mechanical sourcing and verified CAD coordinates stay intact. The public printable lid is the generic Rev D model; the customer-specific geometry is excluded. |
| Keep networking and weather processing on the controller | The physical display is autonomous after boot. A separate local Python simulator exercises the same processing without using scarce controller memory for a web UI. |
| USB service workflow | Signed updates, rollback and storage headroom were not established on the physical device. Documented USB installation gives a recoverable service path. |
| Bounded HTTPS batches and freshness checks | Small batches constrain response size. Clock synchronization and category checks prevent old or unknown observations from presenting as a current category. |
| Four configurable banks, 50-airport limit | Expansion headers can be exercised without assuming a higher device capacity or a larger electrical load is safe. |

## Architecture and testing

NOAA METAR JSON flows through the same shared Python parser and display model on the controller and simulator. The browser speaks to a loopback Python HTTP API and displays written labels as well as color. Configuration backup is intentionally limited to non-secret operational settings. Source and compiled library dependencies can be deployed without the private repository.

Validation exercised configuration ranges, four outputs with mocked CircuitPython peripherals, actual NOAA requests, browser controls across screen widths, local HTTP validation, and repeat simulated operations. The CAD package was preserved and checked against the supplied integrity records. The separate validation report records counts and what remains physically unverified.

Skills demonstrated include embedded I/O design, networking and failure handling, portable frontend development, simulation, automated tests, open-source dependency attribution, mechanical handoff, and customer documentation.

## Five-minute demo for a prospective employer

1. Start the simulator and show the **SIMULATED WEATHER** badge. Search for a station and point out the physical meaning of its bank and pixel index.
2. Show available banks C and D. Move a sample station to one of them and save. Explain the 50-airport release limit and show the four GPIO mappings.
3. Inject an outage and expired reports. Show the indicators clearing and recover to normal. Use LED diagnostic to test one pixel.
4. Open the engineering drawings locally and explain the controller, protected branches and fit gauge. Use an unpersonalized view in a presentation unless the recipient approves disclosure.
5. Explain what the software tests establish and what remains to measure on the bench. Keep the private repository, personalized print and recipient details out of public material.
