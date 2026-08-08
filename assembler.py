from parser import Parser, A_COMMAND, C_COMMAND, L_COMMAND
from symbol_table import SymbolTable

def first_pass(file_path, symbol_table):
    parser = Parser(file_path)
    rom_address = 0
    while parser.has_more_commands():
        parser.advance()
        if parser.command_type() == L_COMMAND:
            symbol_table.add_entry(parser.symbol(), rom_address)
        else:
            rom_address += 1
        # if it's a label, record it in symbol_table at rom_address
        # (don't increment rom_address for labels — they take no ROM slot)
        # otherwise (A or C command), increment rom_address

import code as code_gen  # code.py shadows Python's stdlib 'code' module, so alias it

def second_pass(file_path, symbol_table):
    parser = Parser(file_path)
    output_lines = []
    next_variable_address = 16  # RAM 0-15 reserved for predefined symbols

    while parser.has_more_commands():
        parser.advance()
        command_type = parser.command_type()

        if command_type == L_COMMAND:
            continue  # already handled in first_pass, nothing to output

        elif command_type == A_COMMAND:
            symbol = parser.symbol()
            if symbol.isdigit():
                address = int(symbol)
            elif symbol_table.contains(symbol):
                address = symbol_table.get_address(symbol)
            else:
                symbol_table.add_entry(symbol, next_variable_address)
                address = next_variable_address
                next_variable_address += 1

            binary = "0" + format(address, "015b")
            output_lines.append(binary)

        elif command_type == C_COMMAND:
            # use code_gen.dest(), code_gen.comp(), code_gen.jump() on the
            # parser's dest()/comp()/jump() mnemonics, then stitch together:
            # "111" + comp_bits + dest_bits + jump_bits
            dest_mnemonic = parser.dest()   # e.g. "D"
            comp_mnemonic = parser.comp()   # e.g. "D+A"
            jump_mnemonic = parser.jump()   # e.g. "null"
            dest_bits = code_gen.dest(dest_mnemonic)   # e.g. "010"
            comp_bits = code_gen.comp(comp_mnemonic)   # e.g. "0000010"
            jump_bits = code_gen.jump(jump_mnemonic)   # e.g. "000"
            binary = "111" + comp_bits + dest_bits + jump_bits
            output_lines.append(binary)
    return output_lines

def assemble(input_path, output_path):
    symbol_table = SymbolTable()
    first_pass(input_path, symbol_table)
    output_lines = second_pass(input_path, symbol_table)

    with open(output_path, "w") as f:
        for line in output_lines:
            f.write(line + "\n")


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print("Usage: python assembler.py <file.asm>")
        sys.exit(1)

    input_path = sys.argv[1]
    if not input_path.endswith(".asm"):
        print("Input file must have a .asm extension")
        sys.exit(1)

    output_path = input_path[:-4] + ".hack"
    assemble(input_path, output_path)
    print(f"Assembled {input_path} -> {output_path}")