from vole import format_output

try:
    from float8 import add_float8, FloatOverflowError
except ImportError:
    add_float8 = None
    class FloatOverflowError(Exception):
        pass


class CPU:
    def __init__(self, memory, start_pc=0, trace=False):
        self.memory = memory
        self.registers = [0] * 16
        self.pc = start_pc & 0xFF
        self.ir = 0
        self.trace = trace
        self.halt_reason = ""
        self.output_lines = []
        self.trace_lines = []

    def to_signed(self, val):
        return val - 256 if val >= 128 else val

    def run(self):
        step = 0
        while step < 1000:
            step += 1
            curr_pc = self.pc

            # 1. GETIR (Fetch) - read_byte fonksiyonu ile
            b1 = self.memory.read_byte(curr_pc)
            b2 = self.memory.read_byte((curr_pc + 1) % 256)
            self.ir = (b1 << 8) | b2
            ir_str = f"{self.ir:04X}"

            # 2. PC'yi 2 artir
            self.pc = (curr_pc + 2) % 256

            # 3. COZ (Decode)
            op = (self.ir >> 12) & 0xF
            r  = (self.ir >> 8)  & 0xF
            s  = (self.ir >> 4)  & 0xF
            t  = self.ir & 0xF
            xy = self.ir & 0xFF

            asm = ""
            effect = ""

            # 4. YURUT (Execute)
            if op == 0:
                asm = "INVALID"
                effect = "error"
                self.halt_reason = f"INVALID INSTRUCTION at PC={curr_pc:02X}"
                if self.trace:
                    self.trace_lines.append(f"{step:4d} {curr_pc:02X} {ir_str} {asm:<20} {effect}")
                return

            elif op == 1:  # LOAD R <- [XY]
                val = self.memory.read_byte(xy)
                self.registers[r] = val
                asm = f"LOAD R{r:X} <- [{xy:02X}]"
                effect = f"R{r:X}={val:02X}"

            elif op == 2:  # LOAD R <- XY
                self.registers[r] = xy
                asm = f"LOAD R{r:X} <- {xy:02X}"
                effect = f"R{r:X}={xy:02X}"

            elif op == 3:  # STORE [XY] <- R
                val = self.registers[r]
                self.memory.write_byte(xy, val)
                asm = f"STORE [{xy:02X}] <- R{r:X}"
                effect = f"[{xy:02X}]={val:02X}"

            elif op == 4:  # MOVE S <- R (0RS formatinda R'yi S'ye kopyalar)
                val = self.registers[s]
                self.registers[t] = val
                asm = f"MOVE R{t:X} <- R{s:X}"
                effect = f"R{t:X}={val:02X}"

            elif op == 5:  # ADD (Two's complement tam sayi toplama)
                v1 = self.registers[s]
                v2 = self.registers[t]
                res = (v1 + v2) & 0xFF
                self.registers[r] = res
                asm = f"ADD R{r:X} <- R{s:X} + R{t:X}"
                s1, s2, sr = self.to_signed(v1), self.to_signed(v2), self.to_signed(res)
                if (s1 > 0 and s2 > 0 and sr < 0) or (s1 < 0 and s2 < 0 and sr >= 0):
                    effect = f"R{r:X}={res:02X} (overflow)"
                else:
                    effect = f"R{r:X}={res:02X}"

            elif op == 6:  # ADD Float (C modulu hazir olunca otomatik calisir)
                asm = f"ADDF R{r:X} <- R{s:X} + R{t:X}"
                if add_float8 is None:
                    raise RuntimeError("float8.py modulu henuz eklenmedi.")
                try:
                    res = add_float8(self.registers[s], self.registers[t])
                    self.registers[r] = res
                    effect = f"R{r:X}={res:02X}"
                except FloatOverflowError:
                    effect = "FLOAT OVERFLOW"
                    self.halt_reason = f"FLOAT OVERFLOW at PC={curr_pc:02X}"
                    if self.trace:
                        self.trace_lines.append(f"{step:4d} {curr_pc:02X} {ir_str} {asm:<20} {effect}")
                    return

            elif op == 7:  # OR
                res = self.registers[s] | self.registers[t]
                self.registers[r] = res
                asm = f"OR R{r:X} <- R{s:X} | R{t:X}"
                effect = f"R{r:X}={res:02X}"

            elif op == 8:  # AND
                res = self.registers[s] & self.registers[t]
                self.registers[r] = res
                asm = f"AND R{r:X} <- R{s:X} & R{t:X}"
                effect = f"R{r:X}={res:02X}"

            elif op == 9:  # XOR
                res = self.registers[s] ^ self.registers[t]
                self.registers[r] = res
                asm = f"XOR R{r:X} <- R{s:X} ^ R{t:X}"
                effect = f"R{r:X}={res:02X}"

            elif op == 0xA:  # ROTATE R saga X bit
                shift = t % 8
                val = self.registers[r]
                res = ((val >> shift) | (val << (8 - shift))) & 0xFF
                self.registers[r] = res
                asm = f"ROT R{r:X} >> {t:X}"
                effect = f"R{r:X}={res:02X}"

            elif op == 0xB:  # JUMP R == R0 ise XY'ye atla
                asm = f"JUMP {xy:02X} if R{r:X}==R0"
                if self.registers[r] == self.registers[0]:
                    self.pc = xy
                    effect = f"PC={xy:02X}"
                else:
                    effect = "no jump"

            elif op == 0xC:  # HALT
                asm = "HALT"
                self.halt_reason = f"HALT at PC={curr_pc:02X}"
                if self.trace:
                    self.trace_lines.append(f"{step:4d} {curr_pc:02X} {ir_str} {asm:<20}")
                return

            elif op == 0xD:  # LOAD: R <- [S]
                addr = self.registers[t]
                val = self.memory.read_byte(addr)
                self.registers[r] = val
                asm = f"LOAD R{r:X} <- [R{t:X}]"
                effect = f"R{r:X}={val:02X}"

            elif op == 0xE:  # STORE: [S] <- R
                addr = self.registers[t]
                val = self.registers[r]
                self.memory.write_byte(addr, val)
                asm = f"STORE [R{t:X}] <- R{r:X}"
                effect = f"[{addr:02X}]={val:02X}"

            elif op == 0xF:  # OUTPUT - format_output fonksiyonu ile
                val = self.registers[r]
                out_str = format_output(val, t)
                self.output_lines.append(out_str)
                asm = f"OUT R{r:X} (mode {t})"
                effect = f"output: {out_str}"

            if self.trace:
                self.trace_lines.append(f"{step:4d} {curr_pc:02X} {ir_str} {asm:<20} {effect}".rstrip())

        self.halt_reason = "STEP LIMIT REACHED"
