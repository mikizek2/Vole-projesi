# Role A: Memory, loader, output, and CLI

## Files

- `memory.py`: 256-byte memory, checked byte access, and the program-file loader.
- `vole.py`: command-line options, OUTPUT formatting, trace/output rendering,
  and final-state rendering.
- `tests/role_a_test1.txt` and `tests/role_a_test2.txt`: two manually calculated
  programs for memory and output behavior.

## CPU integration contract for Role B

`vole.py` imports `CPU` from `cpu.py` and constructs it as
`CPU(memory, start_pc=start, trace=trace)`. The CPU must:

- expose 16 byte-valued registers as `registers`;
- expose byte-valued `pc`, 16-bit `ir`, and text `halt_reason`;
- implement `run()`;
- collect already formatted OUTPUT values in `output_lines`;
- collect trace record strings in `trace_lines` when tracing is enabled;
- use `memory.read_byte` and `memory.write_byte` for memory access;
- format F instructions with `from vole import format_output`.

The CLI prints OUTPUT records, then TRACE records when requested, then the
final stop reason, PC, IR, all registers, and memory cells written by execution.

## Hand-calculated expected results

See `tests/BEKLENEN_SONUCLAR.md`. Test 1 adds 5 and 7, stores 12 at `80`, and
prints 12. Test 2 stores `0A` at `0C`, loads it back, and prints unsigned 10.
