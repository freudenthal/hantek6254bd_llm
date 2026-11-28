# Stage 020 — protocol references

**Status:** NOT STARTED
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

* [ ] Both reference files exist and are under 40 KB each.
* [ ] Each reference file gives the upstream commit hash and the license.
* [ ] The start-up sequence is complete and in order, with every control request parameter.
* [ ] The frame format covers the 1, 2, and 4 channel modes.
* [ ] The calibration table layout and its use are written, or marked as an open point.
* [ ] Section 70 answers the firmware upload question with evidence from the code.
* [ ] `specifications.md` §41 has no `ASSUMPTION:` that the upstream code can settle.
* [ ] The `.llm` commit starts with `stage-020:`.

## New corrections

## Run log

## Mandatory actions for the next run

* Follow the Boot protocol in `.llm/readme.md`. Start at step 1 of the Initial plan.

## Optional fixes

* Read the pyhantek and hantek6004 projects. hantek6254bd-mac names them as earlier sources.
  Add a reference file only if they give facts that the two main sources do not give.

## Open questions
