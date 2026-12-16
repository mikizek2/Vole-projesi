from fractions import Fraction
import unittest

from float8 import FloatOverflow, add, decode, encode


class Float8Tests(unittest.TestCase):
    def test_reference_add_truncates_instead_of_rounding(self):
        # 2.5 (0x6A) + 0.125 (0x28) = 2.625, truncated to 2.5 (0x6A).
        self.assertEqual(add(0x6A, 0x28), 0x6A)

    def test_signed_addition(self):
        # -1.5 (0xDC) + 0.5 (0x48) = -1.0 (0xD8).
        self.assertEqual(add(0xDC, 0x48), 0xD8)

    def test_underflow_encodes_zero(self):
        self.assertEqual(encode(Fraction(1, 64)), 0)
        self.assertEqual(encode(Fraction(-1, 64)), 0)

    def test_smallest_normalized_value(self):
        self.assertEqual(encode(Fraction(1, 32)), 0x08)
        self.assertEqual(decode(0x08), Fraction(1, 32))

    def test_overflow_raises_for_cpu_to_report(self):
        with self.assertRaises(FloatOverflow):
            add(0x7F, 0x48)  # 7.5 + 0.5 = 8.0, which needs exponent +4

    def test_decode_is_exact_and_zero_is_canonical(self):
        self.assertEqual(decode(0x6A), Fraction(5, 2))
        self.assertEqual(decode(0x28), Fraction(1, 8))
        self.assertEqual(decode(0x80), Fraction(0))
        self.assertEqual(encode(decode(0xD8)), 0xD8)

    def test_rejects_values_outside_one_byte(self):
        with self.assertRaises(ValueError):
            decode(256)

    def test_encode_rejects_python_float(self):
        with self.assertRaises(TypeError):
            encode(2.5)


if __name__ == "__main__":
    unittest.main()
