"""usbprobe: find the Hantek 6254BD through libusb and do the read-only start-up checks.

Run from the workspace root:
    uv run --project hantek6254 python .llm\\instruments\\usbprobe\\usbprobe.py

Steps (references/hantek6254bd-mac.md section 30, steps 1, 2, 4, 6, 7, 8):
  1. Find VID 04B5 PID 6CDE. Print the device, configuration, interface, and endpoint descriptors.
  2. Vendor wake: control OUT 0xEA, 10 zero bytes. A STALL is accepted.
  3. Ping: control IN 0xB2, 10 bytes. Byte 0 must be 1 (high-speed link).
  4. ID string: control IN 0xA2 wValue 0x1580, 71 bytes.
  5. Begin command (0xB3) and ping, then control IN 0xA2 wValue 0x15E0, 8 bytes.

No bulk transfer and no register write. Exit code 0 on success, 1 on failure.
"""

import sys

import libusb_package
import usb.core
import usb.util

VID, PID = 0x04B5, 0x6CDE
TIMEOUT_MS = 1000
LIBUSB_ERROR_PIPE = -9
BEGIN_COMMAND = bytes([0x0F, 0x03, 0x03, 0x03, 0, 0, 0, 0, 0, 0])


def hexdump(data):
    data = bytes(data)
    lines = []
    for off in range(0, len(data), 16):
        chunk = data[off:off + 16]
        hx = " ".join(f"{b:02X}" for b in chunk)
        asc = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        lines.append(f"    {off:04X}  {hx:<47}  {asc}")
    return "\n".join(lines)


def fail(message):
    print(f"FAIL: {message}")
    sys.exit(1)


def print_descriptors(dev):
    print("Device descriptor:")
    print(f"    bcdUSB {dev.bcdUSB:04X}, class {dev.bDeviceClass:02X}, "
          f"bMaxPacketSize0 {dev.bMaxPacketSize0}, bcdDevice {dev.bcdDevice:04X}")
    print(f"    VID {dev.idVendor:04X}, PID {dev.idProduct:04X}, "
          f"bNumConfigurations {dev.bNumConfigurations}")
    print(f"    bus {dev.bus}, address {dev.address}, port path {dev.port_numbers}, "
          f"speed {dev.speed} (3 = high speed)")
    for name, index in (("Manufacturer", dev.iManufacturer), ("Product", dev.iProduct),
                        ("Serial", dev.iSerialNumber)):
        if index:
            try:
                print(f"    {name}: {usb.util.get_string(dev, index)!r}")
            except (usb.core.USBError, ValueError) as exc:
                print(f"    {name}: string {index} not readable ({exc})")
    for cfg in dev:
        print(f"Configuration {cfg.bConfigurationValue}: {cfg.bNumInterfaces} interface(s), "
              f"bmAttributes {cfg.bmAttributes:02X}, MaxPower {cfg.bMaxPower * 2} mA")
        for intf in cfg:
            print(f"    Interface {intf.bInterfaceNumber} alt {intf.bAlternateSetting}: "
                  f"class {intf.bInterfaceClass:02X}/{intf.bInterfaceSubClass:02X}/"
                  f"{intf.bInterfaceProtocol:02X}, {intf.bNumEndpoints} endpoint(s)")
            for ep in intf:
                direction = "IN " if usb.util.endpoint_direction(
                    ep.bEndpointAddress) == usb.util.ENDPOINT_IN else "OUT"
                kind = {0: "control", 1: "isochronous", 2: "bulk", 3: "interrupt"}[
                    usb.util.endpoint_type(ep.bmAttributes)]
                print(f"        Endpoint {ep.bEndpointAddress:02X} {direction} {kind}, "
                      f"wMaxPacketSize {ep.wMaxPacketSize}, bInterval {ep.bInterval}")


def ping(dev):
    reply = bytes(dev.ctrl_transfer(0xC0, 0xB2, 0, 0, 10, TIMEOUT_MS))
    print(f"Ping 0xB2 reply ({len(reply)} bytes):\n{hexdump(reply)}")
    if len(reply) < 1 or reply[0] != 0x01:
        fail("ping byte 0 is not 1. The link is not high speed. Use a USB 2.0 port directly "
             "on the PC.")
    return reply


def main():
    backend = libusb_package.get_libusb1_backend()
    if backend is None:
        fail("libusb-1.0.dll from libusb_package did not load.")

    dev = usb.core.find(idVendor=VID, idProduct=PID, backend=backend)
    if dev is None:
        fail(f"no device {VID:04X}:{PID:04X} found. Connect the scope and check Device Manager.")

    print_descriptors(dev)

    try:
        cfg = dev.get_active_configuration()
        if cfg.bConfigurationValue != 1:
            dev.set_configuration(1)
        usb.util.claim_interface(dev, 0)
    except (usb.core.USBError, NotImplementedError) as exc:
        fail(f"libusb cannot open the scope ({exc}). Is WinUSB bound to it? Run Zadig "
             "(stage 030 step 4).")
    print("Opened. Configuration 1 active, interface 0 claimed.")

    try:
        try:
            dev.ctrl_transfer(0x40, 0xEA, 0, 0, bytes(10), TIMEOUT_MS)
            print("Vendor wake 0xEA: accepted.")
        except usb.core.USBError as exc:
            if exc.backend_error_code == LIBUSB_ERROR_PIPE or exc.errno == 32:
                print(f"Vendor wake 0xEA: STALL (accepted). errno {exc.errno}, "
                      f"libusb code {exc.backend_error_code}.")
            else:
                raise

        ping(dev)

        ident = bytes(dev.ctrl_transfer(0xC0, 0xA2, 0x1580, 0, 71, TIMEOUT_MS))
        print(f"ID string 0xA2/0x1580 ({len(ident)} bytes):\n{hexdump(ident)}")
        text = "".join(chr(b) if 32 <= b < 127 else "." for b in ident)
        pcb = "".join(c for c in text[14:19] if c.isdigit())
        print(f"    PCB revision (characters 14-18): {pcb or 'none'!r}")
        print(f"    Serial (characters 20-27): {text[20:28]!r}")

        dev.ctrl_transfer(0x40, 0xB3, 0, 0, BEGIN_COMMAND, TIMEOUT_MS)
        ping(dev)
        unknown = bytes(dev.ctrl_transfer(0xC0, 0xA2, 0x15E0, 0, 8, TIMEOUT_MS))
        print(f"Info 0xA2/0x15E0 ({len(unknown)} bytes):\n{hexdump(unknown)}")
    except usb.core.USBError as exc:
        fail(f"transfer failed: {exc} (errno {exc.errno}, libusb code {exc.backend_error_code}).")
    finally:
        usb.util.dispose_resources(dev)

    print("PASS: the scope answers the wake, the ping, and the info reads.")


if __name__ == "__main__":
    main()
