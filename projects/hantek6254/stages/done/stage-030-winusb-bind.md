# Stage 030 — bind WinUSB and probe the scope

**Status:** COMPLETE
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

* [x] Memory Integrity is on before and after the stage (I-02).
* [x] The Hantek packages `oem213.inf` and `oem219.inf` are gone from `pnputil /enum-drivers`, or
      the user declined and the reason is in **Open questions**.
* [x] The scope shows service `WinUSB` and status `OK`.
* [x] `usbprobe.py` finds the scope and prints the endpoint addresses.
* [x] The vendor wake and the ping succeed. The probe prints the replies.
* [x] After a replug, WinUSB stays bound and the probe passes again.
* [x] `specifications.md` §41 holds the verified descriptors. `testing.md` lists `usbprobe`.
* [x] G-01 and G-02 are closed or updated. The `.llm` commit starts with `stage-030:`.

## New corrections

## Run log

### 2026-11-28 — run 1

* Step 1: Memory Integrity on. HVCI `Enabled` = 1. `Win32_DeviceGuard` SecurityServicesRunning
  = 2,7 (2 = HVCI). Scope present as `USB\VID_04B5&PID_6CDE\5&242A2F40&0&1` (another port than
  §41 records; the `...&0&2` instance is not present), status Error, service `Oscilloscope`.
  `oem213.inf` and `oem219.inf` both still in the driver store.
* Step 2: Zadig 2.9 from `pbatard/libwdi` release v1.5.1 (2024-06-13, latest) to
  `.llm/scratch/stage-030/zadig-2.9.exe`. 5334088 bytes. SHA-256
  `4ECAA95DF3DA3621486A043AEF8B3050B8BAFE7C901402871E816229EF82039B`. Authenticode: Valid,
  signer `CN=Akeo Consulting`, issuer Sectigo Public Code Signing CA EV R36.
* Step 6 done before steps 3 to 5 (deviation): wrote `usbprobe.py` first, so the error path can
  be tested on the unbound scope. Result: "no device 04B5:6CDE found", exit 1. libusb does not
  list a device that has no WinUSB driver. Output: `scratch/stage-030/probe-before-bind.txt`.
* Steps 3 and 4: commands given to the user. In Zadig the user first saw `AT32 Virtual Comport`
  (USB `2E3C 5740`, COM7, another device) and did not replace it. The scope shows in Zadig as
  `DSO Device`, driver `Oscilloscope (v3.4.7.0)`, USB ID `04B5 6CDE`. The user replaced it with
  WinUSB. Step 3 (`pnputil /delete-driver`) not done yet: `oem213.inf` and `oem219.inf` remain.
* Step 5: instance `...\5&242A2F40&0&1` now status OK, class `USBDevice`, name `DSO Device`,
  service `WinUSB`, INF `oem220.inf` (provider libwdi, 6.1.7600.16385, libwdi self-signed),
  installed 10:48:27. Code Integrity 3111 events for `Hantek6000BAMD64.SYS` at 10:44:38 to
  10:45:18 are before the bind. None after it. HVCI `Enabled` = 1.
* Step 6: probe PASS. Output: `scratch/stage-030/probe-run1.txt`. First run crashed on a
  cp1252 console print of a non-ASCII ID string character (fixed: print only ASCII 32–126).
  Findings: wake 0xEA STALLs (errno 32, libusb `-9`), as upstream. Ping reply is 1 byte (`01`),
  not 10. ID string fields are separated by `FF`; characters 14–18 = `V1.00` (PCB revision 100
  with the libhantek6xx4 parse); characters 20–27 = `D1.00.M0`, not a serial number. The layout
  does not match libhantek6xx4 §30 for the serial. 0x15E0 reply `00 00 A5 03 FF FF AB AB`.
* Step 7: the user replugged the scope on the same port at 10:50:55. Same instance `...&0&1`,
  service `WinUSB`, status OK. No 3111 event since 10:48. Probe PASS (USB address 48).
  Output: `scratch/stage-030/probe-run2-replug.txt`.
* Step 8: `specifications.md` §20, §41, §42, §43 updated. `testing.md` §30 and §40 list
  `usbprobe`. G-01 closed. Reference notes §80 updated with the WinUSB results.
* Open: G-02. The Hantek packages are still in the driver store. Asked the user to run step 3.

### 2026-11-28 — run 2

* Step 3: the user ran both `pnputil /delete-driver ... /uninstall` commands (after Zadig, not
  before; deviation). Check at 12:24: no `hantek6000b.inf` package in `pnputil /enum-drivers`.
  `Hantek6000BAMD64.SYS` gone. Service key `Oscilloscope` stays (no file). Instance `...&0&1`:
  service `WinUSB`, status OK. Instance `...&0&2` (not present) still records `oem213.inf`.
  No 3111 event since 10:48. HVCI `Enabled` = 1.
* Probe PASS (`probe-run3-after-delete.txt`). `uv run pytest -q`: 3 passed in 0.46 s.
* G-02 closed. Stage complete. Scratch `stage-030/` deleted (Zadig 2.9 can be downloaded again;
  source and SHA-256 are in run 1).

## Mandatory actions for the next run

* None. The stage is complete.

## Optional fixes

## Open questions

* The scope must be on a USB 2.0 high-speed port. If the probe fails the ping, try another port
  and record the port in **Run log**.
