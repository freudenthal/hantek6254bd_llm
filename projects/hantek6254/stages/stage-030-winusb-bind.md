# Stage 030 — bind WinUSB and probe the scope

**Status:** NOT STARTED
**Updated:** 2026-11-28
**Cap:** 16 KB of plan text. 3 run log entries.

## Required reading

* `projects/hantek6254/specifications.md` — §41 USB device, §43 Windows driver state.
* `projects/hantek6254/decisions.md` — §10.
* `projects/hantek6254/invariants.md` — I-02.
* `projects/hantek6254/known-gaps.md` — G-01, G-02.
* `.llm/references/hantek6254bd-mac.md` — §20 USB, §30 Start-up sequence.
* `.llm/instruments/readme.md` — all.

## Objective

Bind the Microsoft WinUSB driver to the scope with Memory Integrity on. Prove with a probe that
libusb opens the scope and that the scope answers a vendor wake and a ping.

## Not in this stage

* No product code. The probe is an instrument in `.llm/instruments/`.
* No register writes beyond the start-up steps that the reference names for wake and ping.
* No acquisition.

## Deliverables

* `.llm/instruments/usbprobe/usbprobe.py` — finds VID `04B5` PID `6CDE` through pyusb and
  `libusb_package`. Prints the device, configuration, interface, and endpoint descriptors. Does
  the vendor wake and the ping. Reads the 71-byte and the 8-byte control replies. Prints hex.
  Exits with a clear message if the device is missing or if libusb cannot open it.
* Updated `specifications.md` §41 and §43, `testing.md` §30 and §40, `known-gaps.md`.

## Initial plan

1. Confirm that Memory Integrity is on (I-02). Record the value.
2. Download Zadig from its official source (`https://zadig.akeo.ie/` or the
   `pbatard/libwdi` GitHub releases) into `.llm/scratch/stage-030/`. Check the Authenticode
   signature of the file. The user approved downloads for this project on 2026-11-28.
3. Tell the user to remove the Hantek driver packages, so Windows cannot bind them again (G-02).
   Show the exact commands. The user runs them in an administrator PowerShell:
   `pnputil /delete-driver oem213.inf /uninstall` and
   `pnputil /delete-driver oem219.inf /uninstall`.
   Confirm with the user first. The vendor copies stay in the workspace folders, so the user can
   install them again. Do not run an elevated command for the user.
4. Tell the user to connect the scope and run Zadig as administrator: Options > List All
   Devices, select `Hantek6000B` (USB ID `04B5 6CDE`), target driver WinUSB, Replace Driver.
5. Verify the binding: `Get-PnpDeviceProperty` gives `DEVPKEY_Device_Service` = `WinUSB` and
   the device status is `OK`. Check that no new Code Integrity event 3111 names a Hantek file.
6. Write `usbprobe.py`. Run it from the workspace root with the product environment:
   `uv run --project hantek6254 python .llm\instruments\usbprobe\usbprobe.py`.
   ASSUMPTION: the product environment from stage 010 holds pyusb and libusb-package.
   Save the output to `.llm/scratch/stage-030/`.
7. Unplug the scope and plug it in again. Run the probe again. Confirm WinUSB stays bound.
8. Record the descriptors and the endpoint addresses in `specifications.md` §41. Update §43.

## Acceptance criteria

* [ ] Memory Integrity is on before and after the stage (I-02).
* [ ] The Hantek packages `oem213.inf` and `oem219.inf` are gone from `pnputil /enum-drivers`, or
      the user declined and the reason is in **Open questions**.
* [ ] The scope shows service `WinUSB` and status `OK`.
* [ ] `usbprobe.py` finds the scope and prints the endpoint addresses.
* [ ] The vendor wake and the ping succeed. The probe prints the replies.
* [ ] After a replug, WinUSB stays bound and the probe passes again.
* [ ] `specifications.md` §41 holds the verified descriptors. `testing.md` lists `usbprobe`.
* [ ] G-01 and G-02 are closed or updated. The `.llm` commit starts with `stage-030:`.

## New corrections

## Run log

## Mandatory actions for the next run

* Follow the Boot protocol in `.llm/readme.md`. Start at step 1 of the Initial plan.
* Stages 010 and 020 must be `COMPLETE` first. The probe needs the stage 010 environment and the
  stage 020 start-up sequence.

## Optional fixes

## Open questions

* The scope must be on a USB 2.0 high-speed port. If the probe fails the ping, try another port
  and record the port in **Run log**.
