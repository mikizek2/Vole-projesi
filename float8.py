"""Exact arithmetic for the project's 8-bit floating-point format.

Layout: sign (1 bit), excess-4 exponent (3 bits), fraction (4 bits).
The represented value is (-1)**sign * (fraction / 16) * 2**exponent.
Fractions are kept as integers and Fraction objects; Python floats are not used.
"""

from fractions import Fraction


class FloatOverflow(OverflowError):
    """Raised when an operation produces an exponent greater than +3."""


def _check_byte(bits: int) -> None:
    if isinstance(bits, bool) or not isinstance(bits, int) or not 0 <= bits <= 0xFF:
        raise ValueError("an 8-bit floating-point value must be an integer from 0 to 255")


def decode(bits: int) -> Fraction:
    """Decode one byte to its exact mathematical value."""
    _check_byte(bits)
    sign = bits >> 7
    exponent = ((bits >> 4) & 0b111) - 4
    mantissa = bits & 0b1111
    if mantissa == 0:
        return Fraction(0)
    magnitude = Fraction(mantissa, 16)
    magnitude *= 2**exponent if exponent >= 0 else Fraction(1, 2**(-exponent))
    return -magnitude if sign else magnitude


def encode(value: int | Fraction) -> int:
    """Encode an integer or exact rational, truncating discarded bits."""
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        raise TypeError("encode expects an int or fractions.Fraction")
    value = Fraction(value)
    if value == 0:
        return 0

    sign = 1 if value < 0 else 0
    magnitude = abs(value)
    # Search only the legal exponent range, using exact rational arithmetic.
    # The normalized mantissa must be in [1/2, 1).
    for exponent in range(-4, 4):
        scale = (
            Fraction(2**exponent)
            if exponent >= 0
            else Fraction(1, 2 ** (-exponent))
        )
        normalized = magnitude / scale
        if Fraction(1, 2) <= normalized < 1:
            mantissa = int(normalized * 16)  # Drop extra bits; never round.
            return (sign << 7) | ((exponent + 4) << 4) | mantissa

    if magnitude >= 8:
        raise FloatOverflow("FLOAT OVERFLOW")
    return 0


def add(lhs: int, rhs: int) -> int:
    """Add two encoded values and return the normalized, truncated byte."""
    return encode(decode(lhs) + decode(rhs))


# Descriptive aliases make the module easy to connect to different CPU APIs.
decode_float8 = decode
encode_float8 = encode
add_float8 = add
