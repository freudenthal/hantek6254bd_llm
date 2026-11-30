# hantek6254 — backlog

**Role:** stages that are not written yet. One line each.
**Cap:** 6 KB.
**Updated:** 2026-11-29

| Planned number | Title | Why it is needed | Depends on |
|---|---|---|---|
| 140 | Generator trim | G-12: offset and DC × 1/1.0695 and −11.3 mV; amplitude about +3 % (meter, `amp.csv` of stage 130). A `generator` part in `volts-cal.json` (stage 135); `crosscheck export` writes it; check with `amp` and a DC check against the meter. Split from backlog 135 (stage budget). | 135 |
| 145 | Smallest ranges against the meter | G-15: verify the 2 and 5 mV/div factors (levels centred on the −5.5 mV offset, up and down order against zero drift, more levels); find the cause of the −5.5 mV offset (ground or input). CH3 needs G-14 fixed first. | 135 |
