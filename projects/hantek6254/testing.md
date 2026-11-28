# hantek6254 — testing

**Role:** how the project is verified. Check registry and instruments.
**Cap:** 40 KB.
**Updated:** 2026-11-28

## 10. Verification method

The verification command is `none` until stage 010 sets it. Until then, a stage verifies by its
acceptance criteria.

After stage 010, the verification command runs the unit tests. Unit tests need no hardware
(invariant I-03).

A hardware check needs the scope on a USB 2.0 high-speed port. A hardware check is manual. It is
not part of the verification command. Record each hardware check result in `measurements.md`.

## 20. Check registry

| Check | What it proves | Where it runs |
|---|---|---|

## 30. Instruments

| Instrument | Path | Purpose |
|---|---|---|

<!-- Stage 030 adds the planned instrument `usbprobe` at `.llm/instruments/usbprobe/`. It finds
     the scope, prints the bound driver and the USB descriptors, and does one vendor wake. -->

## 40. How to run

```
none yet
```
