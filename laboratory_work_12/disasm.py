def disasm(compiler):
    lines = []
    for index, instruction in enumerate(compiler.code):
        arg = "" if instruction.arg is None else str(instruction.arg)
        lines.append(f"{index:2d}  {instruction.op:<14} {arg}".rstrip())
    return "\n".join(lines)
