#!/usr/bin/env python3
"""Zkouška komunikace s měničem EV210 přes RS485 (Modbus RTU) – pouze čtení.

Skript posílá jen funkci 0x03 (čtení registrů). Neumí nic zapsat, spustit ani zastavit vřeteno.

    pip install pyserial
    python tools/vfd_read.py --port COM7              # stav, poruchy a parametry
    python tools/vfd_read.py --port COM7 --scan       # hledání rychlosti a formátu, když měnič neodpovídá
    python tools/vfd_read.py --port COM7 --monitor    # opakované čtení stavu (konec Ctrl+C)
    python tools/vfd_read.py --selftest               # kontrola rámců bez hardwaru

Zapojení: A (D+) na svorku 485+, B (D−) na svorku 485−. Výchozí hodnoty skriptu
odpovídají ověřenému kusu (9 600 Bd, 8-N-1, adresa 1); manuál uvádí 19 200 Bd, 8-E-1.
"""
import argparse
import sys
import time

READ = 0x03  # jediný použitý kód funkce

FORMATS = {"8E1": ("E", 1), "8N1": ("N", 1), "8N2": ("N", 2), "8O1": ("O", 1)}
BAUDS = [19200, 9600, 38400, 57600, 115200, 4800, 2400, 1200]

STATES = {1: "chod vpřed", 2: "chod vzad", 3: "stojí"}
FAULTS = {
    0x00: "bez poruchy", 0x02: "nadproud při rozběhu", 0x03: "nadproud při doběhu",
    0x04: "nadproud při stálé rychlosti", 0x05: "přepětí při rozběhu", 0x06: "přepětí při doběhu",
    0x07: "přepětí při stálé rychlosti", 0x08: "přetížení nabíjecího odporu", 0x09: "podpětí",
    0x0A: "přetížení měniče", 0x0B: "přetížení motoru", 0x0C: "výpadek vstupní fáze",
    0x0D: "výpadek výstupní fáze", 0x0E: "přehřátí modulu", 0x0F: "vnější porucha",
    0x10: "chyba komunikace", 0x12: "chyba měření proudu", 0x13: "chyba měření motoru",
    0x15: "chyba čtení nebo zápisu parametrů", 0x16: "porucha hardwaru měniče",
}
EXCEPTIONS = {1: "neplatná funkce nebo heslo", 2: "neplatná adresa / chyba čtení", 3: "chyba CRC nebo hodnota",
              4: "neplatná adresa", 5: "neplatný parametr", 6: "změna neplatná", 7: "systém zamčen",
              8: "ukládání parametrů"}

# (adresa, název, dělitel, jednotka) – měřítka stavových hodnot je potřeba ověřit proti displeji měniče
LIVE = [
    (0x1001, "výstupní frekvence", 100, "Hz"),
    (0x1002, "napětí DC sběrnice", 10, "V"),
    (0x1003, "výstupní napětí", 1, "V"),
    (0x1004, "výstupní proud", 100, "A"),
    (0x1005, "výstupní výkon", 10, "kW"),
    (0x1007, "otáčky", 1, "ot/min"),
]

# (kód, popis, dělitel, jednotka, očekávaná hodnota pro vřeteno 220 V / 400 Hz / 24 000 ot/min / 6 A)
PARAMS = [
    ("P0-01", "způsob řízení", 1, "", 2),
    ("P0-02", "zdroj povelů (0 panel, 2 sběrnice)", 1, "", 0),
    ("P0-03", "zdroj frekvence (4 potenciometr, 9 sběrnice)", 1, "", 4),
    ("P0-10", "maximální frekvence", 100, "Hz", 400),
    ("P0-12", "horní mez frekvence", 100, "Hz", 400),
    ("P0-14", "dolní mez frekvence", 100, "Hz", 100),
    ("P0-17", "rozběh (jednotka podle P0-19)", 10, "s", 10),
    ("P0-18", "doběh (jednotka podle P0-19)", 10, "s", 10),
    ("P1-01", "výkon motoru", 10, "kW", 2.2),
    ("P1-02", "napětí motoru", 1, "V", 220),
    ("P1-03", "proud motoru", 100, "A", 6.0),
    ("P1-04", "frekvence motoru", 100, "Hz", 400),
    ("P1-05", "otáčky motoru", 1, "ot/min", 24000),
    ("P3-00", "V/F křivka", 1, "", 0),
    ("P6-10", "způsob zastavení", 1, "", 0),
    ("P8-13", "zákaz zpětné rotace", 1, "", 1),
    ("P9-00", "ochrana proti přetížení motoru", 1, "", 1),
    ("Pd-00", "rychlost (5 = 9600, 6 = 19200)", 1, "", None),
    ("Pd-01", "formát (1 = 8-E-1, 3 = 8-N-1)", 1, "", None),
    ("Pd-02", "adresa", 1, "", None),
    ("Pd-05", "protokol (1 = standardní Modbus)", 1, "", None),
]


def crc16(data):
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return bytes((crc & 0xFF, crc >> 8))


def param_address(code):
    """P3-12 -> 0xF30C, Pd-02 -> 0xFD02"""
    group, number = code[1:].split("-")
    return 0xF000 | (int(group, 16) << 8) | int(number)


def request(slave, register):
    body = bytes((slave, READ, register >> 8, register & 0xFF, 0, 1))
    return body + crc16(body)


def parse(slave, buf):
    """Vrátí hodnotu registru, nebo None, dokud v bufferu není celý platný rámec."""
    for i in range(len(buf)):
        for func, size in ((READ, 7), (READ | 0x80, 5)):
            frame = buf[i:i + size]
            if len(frame) < size or frame[0] != slave or frame[1] != func or crc16(frame[:-2]) != frame[-2:]:
                continue
            if func != READ:
                raise ValueError("měnič vrátil chybu %d (%s)" % (frame[2], EXCEPTIONS.get(frame[2], "neznámá")))
            if frame[2] == 2:
                return (frame[3] << 8) | frame[4]
    return None


class Bus:
    def __init__(self, port, baud, fmt, slave, timeout, verbose):
        import serial  # až tady, aby --selftest běžel i bez pyserial
        parity, stop = FORMATS[fmt]
        self.ser = serial.Serial(port, baud, bytesize=8, parity=parity, stopbits=stop, timeout=0.02)
        self.slave, self.timeout, self.verbose = slave, timeout, verbose

    def read(self, register):
        frame = request(self.slave, register)
        time.sleep(0.02)  # klid na sběrnici mezi rámci
        self.ser.reset_input_buffer()
        self.ser.write(frame)
        buf, end = b"", time.time() + self.timeout
        try:
            while time.time() < end:
                buf += self.ser.read(64)
                value = parse(self.slave, buf)
                if value is not None:
                    return value
        finally:
            if self.verbose:
                print("    TX %s | RX %s" % (frame.hex(" "), buf.hex(" ") or "-"))
        junk = buf.replace(frame, b"")
        raise TimeoutError("neplatná data: " + junk.hex(" ") if junk else "bez odpovědi")

    def close(self):
        self.ser.close()


def show_live(bus):
    state = bus.read(0x3000)
    print("  3000H  stav                    %s (%d)" % (STATES.get(state, "neznámý"), state))
    try:
        fault = bus.read(0x8000)
        print("  8000H  porucha                 %s (0x%02X)" % (FAULTS.get(fault, "viz manuál"), fault))
    except (TimeoutError, ValueError) as e:
        print("  8000H  porucha                 nepřečteno: %s" % e)
    for reg, name, div, unit in LIVE:
        try:
            raw = bus.read(reg)
            print("  %04XH  %-22s  %g %s   (surově %d)" % (reg, name, raw / div, unit, raw))
        except (TimeoutError, ValueError) as e:
            print("  %04XH  %-22s  nepřečteno: %s" % (reg, name, e))


def show_params(bus):
    for code, name, div, unit, want in PARAMS:
        try:
            raw = bus.read(param_address(code))
        except (TimeoutError, ValueError) as e:
            print("  %s  %-46s nepřečteno: %s" % (code, name, e))
            continue
        value = raw / div
        note = ""
        if want is not None:
            note = "OK" if abs(value - want) < 1e-6 else "očekáváno %g" % want
        print("  %s  %-46s %8g %-6s (surově %5d)  %s" % (code, name, value, unit, raw, note))


def scan(args):
    print("Hledám měnič na %s, adresa %d (čte se jen stav 3000H)..." % (args.port, args.addr))
    for baud in BAUDS:
        for fmt in FORMATS:
            bus = Bus(args.port, baud, fmt, args.addr, args.timeout, args.verbose)
            try:
                state = bus.read(0x3000)
                print("Odpověď: %d Bd, %s, stav %s" % (baud, fmt, STATES.get(state, state)))
                print("Spusť: python tools/vfd_read.py --port %s --baud %d --format %s" % (args.port, baud, fmt))
                return 0
            except TimeoutError:
                pass
            except ValueError as e:
                print("Měnič odpovídá (%d Bd, %s), ale: %s" % (baud, fmt, e))
                return 0
            finally:
                bus.close()
    print("Bez odpovědi.")
    return 1


def selftest():
    # známý rámec Modbus: 01 03 00 00 00 01 -> CRC 84 0A
    assert request(1, 0x0000).hex(" ") == "01 03 00 00 00 01 84 0a"
    assert param_address("P3-12") == 0xF30C and param_address("Pd-02") == 0xFD02
    body = bytes((1, READ, 2, 0x9C, 0x40))
    good = body + crc16(body)
    assert parse(1, good) == 40000
    assert parse(1, request(1, 0xF00A) + good) == 40000      # převodník s echem
    assert parse(1, good[:-1]) is None                       # neúplný rámec
    assert parse(1, good[:-1] + bytes((good[-1] ^ 1,))) is None
    err = bytes((1, READ | 0x80, 4))
    try:
        parse(1, err + crc16(err))
    except ValueError:
        pass
    else:
        raise AssertionError("chybová odpověď neodhalena")
    print("selftest OK")
    return 0


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Čtení měniče EV210 přes Modbus RTU (pouze čtení).")
    ap.add_argument("--port", help="sériový port, např. COM7 nebo /dev/ttyUSB0")
    ap.add_argument("--baud", type=int, default=9600)
    ap.add_argument("--format", choices=FORMATS, default="8N1")
    ap.add_argument("--addr", type=int, default=1, help="adresa měniče 1–247")
    ap.add_argument("--timeout", type=float, default=0.3, help="čekání na odpověď v sekundách")
    ap.add_argument("--scan", action="store_true", help="najít rychlost a formát")
    ap.add_argument("--monitor", action="store_true", help="číst stav opakovaně")
    ap.add_argument("--verbose", action="store_true", help="vypsat odeslané a přijaté bajty")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    if not args.port:
        ap.error("chybí --port")
    if not 1 <= args.addr <= 247:
        ap.error("adresa musí být 1–247")
    try:
        if args.scan:
            return scan(args)
        bus = Bus(args.port, args.baud, args.format, args.addr, args.timeout, args.verbose)
        print("%s, %d Bd, %s, adresa %d – pouze čtení" % (args.port, args.baud, args.format, args.addr))
        try:
            print("\nStav:")
            show_live(bus)
            if args.monitor:
                while True:
                    time.sleep(1)
                    print("\n" + time.strftime("%H:%M:%S"))
                    show_live(bus)
            print("\nParametry:")
            show_params(bus)
        finally:
            bus.close()
        return 0
    except KeyboardInterrupt:
        return 0
    except TimeoutError as e:
        print("Měnič neodpovídá: %s" % e)
        print("Zkontroluj napájení, vodiče 485+ / 485− (zkus je prohodit) a spusť skript s --scan.")
        return 1
    except (ValueError, OSError, ImportError) as e:
        print("Chyba: %s" % e)
        return 1


if __name__ == "__main__":
    sys.exit(main())
