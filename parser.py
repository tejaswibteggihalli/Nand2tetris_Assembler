A_COMMAND = "A_COMMAND"
C_COMMAND = "C_COMMAND"
L_COMMAND = "L_COMMAND"


class Parser:
    def __init__(self, file_path: str):
        """
        Opens the file, strips out comments and whitespace,
        and stores a clean list of instruction strings in self.commands.
        self.current_index tracks which instruction we're on (-1 = before the first).
        """
        with open(file_path, "r") as f:
            raw_lines = f.readlines()

        self.commands = []
        for line in raw_lines:
            # remove inline comments: everything from "//" onward
            line = line.split("//")[0]
            # remove leading/trailing whitespace
            line = line.strip()
            if line:  # skip blank lines
                self.commands.append(line)

        self.current_index = -1
        self.current_command = None

    def has_more_commands(self) -> bool:
        """Return True if there are more commands to process."""
        return self.current_index < len(self.commands) - 1

    def advance(self) -> None:
        """
        Move to the next command. Should only be called if
        has_more_commands() is True. Updates self.current_command.
        """
        self.current_index += 1
        self.current_command = self.commands[self.current_index]

    def command_type(self) -> str:
        """
        Return A_COMMAND, C_COMMAND, or L_COMMAND based on
        self.current_command's first character(s).
        Hint: A-instructions start with '@', L-instructions (labels)
        are wrapped in parens like '(LOOP)', everything else is C.
        """
        if self.current_command[0] == '@':  # A instructions
            return A_COMMAND
        elif self.current_command[0] == '(':
            return L_COMMAND
        else:
            return C_COMMAND

    def symbol(self) -> str:
        """
        For A_COMMAND: return everything after '@'.
        For L_COMMAND: return everything between '(' and ')'.
        Only valid when command_type() is A_COMMAND or L_COMMAND.
        """
        if self.command_type() == A_COMMAND:
            return self.current_command[1:]
        elif self.command_type() == L_COMMAND:
            return self.current_command[1:-1]

    def dest(self) -> str:
        """
        For C_COMMAND only. Return the dest mnemonic (e.g. 'D', 'AMD'),
        or 'null' if there's no '=' in the instruction.
        """
        if "=" not in self.current_command:
            return "null"
        return self.current_command.split("=")[0]

    def comp(self) -> str:
        """
        For C_COMMAND only. Return the comp mnemonic (e.g. 'D+1').
        This sits between '=' and ';' if both are present,
        or is everything before ';' / after '=' otherwise.
        """
        rest = self.current_command
        if "=" in rest:
            rest = rest.split("=")[1]      # drop 'dest=' prefix
        if ";" in rest:
            rest = rest.split(";")[0]      # drop ';jump' suffix
        return rest

    def jump(self) -> str:
        """
        For C_COMMAND only. Return the jump mnemonic (e.g. 'JGT'),
        or 'null' if there's no ';' in the instruction.
        """
        if ";" not in self.current_command:
            return "null"
        return self.current_command.split(";")[1]