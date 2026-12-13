###All code in this repository is handwritten without any LLM assistance other than the README and commit messages###

# Hack Assembler

A from-scratch, two-pass assembler for the **Hack machine language**, written in Python as part of [nand2tetris](https://www.nand2tetris.org/) (Project 6). Translates `.asm` source files into 16-bit binary `.hack` machine code that runs on the Hack CPU built earlier in the course.

## What it does

The Hack platform has two instruction types:

- **A-instructions** (`@value`) — load a constant, address, or symbol into the A register
- **C-instructions** (`dest=comp;jump`) — compute a value via the ALU and optionally store it and/or jump

This assembler resolves labels, variables, and predefined symbols, then translates every instruction into its exact 16-bit binary encoding.

## Features

- Full symbol resolution: labels (`(LOOP)`), variables (`@sum`, auto-assigned RAM addresses starting at 16), and all 23 predefined symbols (`SP`, `LCL`, `ARG`, `R0`–`R15`, `SCREEN`, `KBD`, etc.)
- Two-pass architecture, so labels can be referenced before they're declared in source
- Comment and whitespace stripping
- Complete comp/dest/jump mnemonic tables per the Hack spec (18 ALU operations, all dest/jump combinations)
- Clear errors on malformed instructions rather than silent failures

## Project structure

```
hack_assembler/
├── assembler.py      # entry point — orchestrates the two passes, writes output
├── parser.py         # reads .asm, strips comments, classifies/splits instructions
├── code.py           # comp/dest/jump mnemonic → binary lookup tables
├── symbol_table.py   # predefined symbols + label/variable → address mapping
└── README.md
```

## How it works

**Pass 1** walks the file once, recording the ROM address of every label. Labels don't occupy an instruction slot, so only real A/C-instructions advance the address counter.

**Pass 2** walks the file again, translating each instruction:
- For A-instructions: resolve the symbol — a literal number, an existing label/predefined symbol, or a brand-new variable (assigned the next free RAM address starting at 16)
- For C-instructions: split into `dest`, `comp`, `jump` mnemonics and look up their binary encoding, then pack into `111` + comp(7) + dest(3) + jump(3)

Two passes are required because a label can be referenced (e.g. in a backward jump) before it's declared later in the file.

## Usage

```bash
python3 assembler.py YourProgram.asm
```

Produces `YourProgram.hack` in the same directory — one 16-bit binary instruction per line, ready to load into the Hack CPU emulator.

## Example

```asm
// Add.asm
@2
D=A
@3
D=D+A
@0
M=D
```

```
0000000000000010
1110110000010000
0000000000000011
1110000010010000
0000000000000000
1110001100001000
```

## Testing

Verified against hand-written test programs covering:
- Plain arithmetic (no symbols)
- Labels and conditional jumps
- Variables, loops, and predefined symbols (`SCREEN`, `R0`)

For authoritative correctness, output was compared against the official `.cmp` files from the nand2tetris Project 6 test suite.

## Built as part of

[nand2tetris](https://www.nand2tetris.org/) — *The Elements of Computing Systems* (Nisan & Schocken). This project follows the construction of the Hack ALU and CPU in HDL, so the assembler targets hardware built earlier in the same course.
