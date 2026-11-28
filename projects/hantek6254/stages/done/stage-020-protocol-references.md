# Stage 020 — protocol references

**Status:** COMPLETE
**Updated:** 2026-11-28
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `projects/hantek6254/specifications.md` — §40 External interfaces and data formats.
* `projects/hantek6254/decisions.md` — §30.
* `.llm/references/readme.md` — all.

## Objective

Read the two upstream projects. Write one reference file for each in `.llm/references/`. The
files must let a later stage write the transport and the acquisition code without a second read
of the upstream source.

## Not in this stage

* No product code.
* No hardware access. The scope stays on its present driver.
* No copy of upstream source into `.llm/references/`. Write notes and short quotes only. The
  clones stay in scratch.

## Deliverables

* `.llm/references/hantek6254bd-mac.md`
* `.llm/references/libhantek6xx4.md`
* Updated `specifications.md` §41 and §42: remove or keep each `ASSUMPTION:` with the evidence.

## Initial plan

1. Clone into `.llm/scratch/stage-020/`:
   * `https://github.com/ftjn740/hantek6254bd-mac`
   * libhantek6xx4. ASSUMPTION: the URL is `https://github.com/pvachon/libhantek6xx4`. The
     hantek6254bd-mac file `THIRD_PARTY_NOTICES.md` names the true source and the commit
     `8a036d7`. Use that commit.
   Record the commit hash of each clone in its reference file.
2. Read `usb_transport.py`, `bench_driver.py`, `scope.py`, `waveform.py`, `instrument_setup.py`,
   `usb_check.py`, and the verify scripts in hantek6254bd-mac.
3. Read the libhantek6xx4 source and headers.
4. In each reference file, write these sections. Number in tens.
   * 10 Source, commit, license, file list.
   * 20 USB: VID and PID, interface, endpoints, timeouts, link speed check.
   * 30 Start-up sequence, in order, with each request type, request, wValue, wIndex, and
     length.
   * 40 Register writes: ADC, PLL, front end (volts per division, coupling, offset), timebase,
     trigger. Give the packet layout (for example `struct` format `<BBBHBBB`).
   * 50 Acquisition: arm, wait for trigger, read. Frame format, sample order, interleave, sample
     width, and channel modes (1, 2, 4).
   * 60 Calibration table: how to read it, the layout, and how to apply it to samples.
   * 70 Firmware and FPGA bitstream: is an upload needed? Give the evidence.
   * 80 Differences between the two projects, and the open points.
5. Update `specifications.md` §41 and §42.
6. Delete the clones when the stage moves to `stages/done/`.

## Acceptance criteria

* [x] Both reference files exist and are under 40 KB each.
* [x] Each reference file gives the upstream commit hash and the license.
* [x] The start-up sequence is complete and in order, with every control request parameter.
* [x] The frame format covers the 1, 2, and 4 channel modes.
* [x] The calibration table layout and its use are written, or marked as an open point.
* [x] Section 70 answers the firmware upload question with evidence from the code.
* [x] `specifications.md` §41 has no `ASSUMPTION:` that the upstream code can settle.
* [x] The `.llm` commit starts with `stage-020:`.

## New corrections

## Run log

### 2026-11-28 — run 1

* Baseline: `uv run pytest -q` in `hantek6254\`: 3 passed in 0.68 s.
* Step 1: cloned both upstreams. hantek6254bd-mac at `f5476978` (HEAD, 2026-11-26).
  libhantek6xx4 at `8a036d71` (checked out by hash). The libhantek6xx4 URL
  `https://github.com/pvachon/libhantek6xx4` is confirmed by the hantek6254bd-mac
  `THIRD_PARTY_NOTICES.md`. The ASSUMPTION in step 1 is closed.
* Steps 2–3: read all `.py` files of hantek6254bd-mac except the GUI drawing code in `scope.py`
  (read only the acquisition loop, lines 820–945). Read all libhantek6xx4 sources.
* Step 4: wrote `references/hantek6254bd-mac.md` (15.4 KB) and `references/libhantek6xx4.md`
  (11.5 KB), sections 10–80. Deviation: added §54 (`.hk6254` record file format) to the mac
  reference, because the upstream format can serve stage 090. Backlog 090 now names it.
* Findings for later stages: libhantek6xx4 is incomplete (readback is a `TODO`); use the mac
  sequence. The two sources differ on the ADC mux order, trigger level scale, and capture flags
  (mac reference wins; table in libhantek6xx4.md §80). The calibration table holds offsets only;
  volts use the nominal 25 codes per division. No firmware upload.
* Step 5: `specifications.md` §41 and §42 updated. One ASSUMPTION stays in §42 (FPGA type, from
  sigrok, not in the upstream code). New ASSUMPTION in §42: our PCB is not revision 105.
* Step 6: clones deleted from `.llm/scratch/stage-020/`.
* Optional fix (pyhantek, hantek6004) not done. The two main sources answered every section.

## Mandatory actions for the next run

* None. The stage is complete.

## Optional fixes

* Read the pyhantek and hantek6004 projects. hantek6254bd-mac names them as earlier sources.
  Add a reference file only if they give facts that the two main sources do not give.

## Open questions
