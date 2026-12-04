# hantek6254 — invariants

**Role:** what must stay true. One statement per row. Testable.
**Cap:** 40 KB.
**Updated:** 2026-12-03 (stage 230)

| ID | Invariant | How it is checked |
|---|---|---|
| I-01 | The product loads no Hantek driver and no Hantek DLL. | `git grep -i -E "HTHardDll|HTSoftDll|Hantek6000B.*\.sys"` in the product repository returns no code match. |
| I-02 | Memory Integrity stays on. No stage asks the user to turn it off. | `(Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\DeviceGuard\Scenarios\HypervisorEnforcedCodeIntegrity').Enabled` returns 1 (read only). Stage 220, 2026-12-03: the value exists and returned 1. |
| I-03 | The verification command passes with no scope connected. | `tests/conftest.py` makes `usb.core.find` raise in every test (stage 230), so `uv run pytest -q` proves it with the scope connected or not. `test_smoke.py` checks the guard. |
| I-04 | The GUI thread never does USB I/O. A worker thread does all USB I/O. | Code review of `gui/`. A unit test checks that the GUI starts with the simulated device. |
| I-05 | The product repository keeps the upstream license notices of libhantek6xx4 and hantek6254bd-mac. | `THIRD_PARTY_NOTICES.md` exists and names both projects. |
| I-06 | A protocol value that is not verified on this scope has an `ASSUMPTION:` comment in the code. | Code review at each stage exit. |
