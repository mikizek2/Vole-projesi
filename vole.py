"""Vole command-line runner and output/final-state formatting helpers."""

import argparse
from pathlib import Path
import sys

from memory import Memory, load_program_file


def format_output(value, mode):
    """Format an OUTPUT value for mode 0 (unsigned), 1 (one's comp), 2 (ASCII), 3 (float8)."""
    value &= 0xFF

    if mode == 0:
        return str(value)

    if mode == 1:
        if value < 0x80:
            return str(value)
        magnitude = 0xFF - value
        return "-0" if magnitude == 0 else str(-magnitude)

    if mode == 2:
        return chr(value) if 32 <= value <= 126 else f"\\x{value:02X}"

    if mode == 3:
        # Brookshear-style byte: sign, 3-bit excess-4 exponent, 4-bit mantissa.
        sign = -1 if value & 0x80 else 1
        exponent = ((value >> 4) & 0x07) - 4
        mantissa = (value & 0x0F) / 16
        number = sign * mantissa * (2 ** exponent)
        return str(number)

    raise ValueError("Çıktı modu 0, 1, 2 veya 3 olmalı.")


def format_final_state(reason, pc, ir, registers, memory):
    """Format the required stop reason, PC, IR, registers and runtime-written cells."""
    if len(registers) != 16:
        raise ValueError("Tam olarak 16 kayıt bekleniyor.")

    lines = [
        f"FINAL STATE: {reason}; PC={pc & 0xFF:02X}; IR={ir & 0xFFFF:04X}",
        "REGISTERS:",
    ]
    for number, value in enumerate(registers):
        lines.append(f"R{number:X}: {value & 0xFF:02X}")

    lines.append("CHANGED MEMORY:")
    for address in sorted(memory.changed_addresses):
        lines.append(f"{address:02X}: {memory.read_byte(address):02X}")
    return "\n".join(lines)


def parse_hex_address(text):
    try:
        address = int(text, 16)
    except ValueError as error:
        raise argparse.ArgumentTypeError(
            "Adres onaltılık olmalı; örnek: 00 veya 2A"
        ) from error

    if not 0 <= address <= 0xFF:
        raise argparse.ArgumentTypeError("Adres 00 ile FF arasında olmalı.")
    if address % 2:
        raise argparse.ArgumentTypeError("Başlangıç adresi çift olmalı.")
    return address


def run_program(program_path, start=0, trace=False):
    memory = Memory()
    try:
        load_program_file(program_path, memory)
    except (OSError, ValueError) as error:
        print(f"LOAD ERROR: {error}", file=sys.stderr)
        return 2

    # The CPU module is Role B's part. Its interface is documented in ROLE_A.md.
    try:
        from cpu import CPU
    except ImportError as error:
        print(
            f"SIMULATOR ERROR: cpu.py bulunamadı veya yüklenemedi: {error}",
            file=sys.stderr,
        )
        return 2

    try:
        cpu = CPU(memory, start_pc=start, trace=trace)
        cpu.run()
        for output in cpu.output_lines:
            print(f"OUTPUT: {output}")
        if trace:
            for line in cpu.trace_lines:
                print(f"TRACE: {line}")
        print(format_final_state(
            cpu.halt_reason, cpu.pc, cpu.ir, cpu.registers, memory
        ))
    except Exception as error:
        print(f"SIMULATOR ERROR: {error}", file=sys.stderr)
        return 1

    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run a Vole machine program")
    parser.add_argument("program", type=Path, help="program text file")
    parser.add_argument(
        "--trace", action="store_true", help="print one record per executed step"
    )
    parser.add_argument(
        "--start", metavar="XY", type=parse_hex_address, default=0,
        help="even hexadecimal start address (default: 00)"
    )
    args = parser.parse_args(argv)
    return run_program(args.program, start=args.start, trace=args.trace)


if __name__ == "__main__":
    raise SystemExit(main())
