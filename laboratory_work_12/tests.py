from random import Random
import unittest

from compiler import Compiler, Instruction
from disasm import disasm
from frontend import parse
from interpreter import execute
from vm import run


class CompilerTests(unittest.TestCase):
    def assert_output(self, source, expected, fold=False):
        program = Compiler(fold).compile(parse(source))
        values = []
        run(program, output=values.append)
        self.assertEqual(values, expected)

    def test_reference_listing(self):
        compiler = Compiler().compile(parse("x = 3; print(x * x + 1)"))
        expected = [
            ("LOAD_CONST", 0),
            ("STORE_VAR", 0),
            ("LOAD_VAR", 0),
            ("LOAD_VAR", 0),
            ("MUL", None),
            ("LOAD_CONST", 1),
            ("ADD", None),
            ("PRINT", None),
            ("HALT", None),
        ]
        self.assertEqual(
            compiler.code, [Instruction(*row) for row in expected]
        )
        self.assertEqual(compiler.consts, [3, 1])
        self.assertEqual(compiler.names, {"x": 0})
        self.assertEqual(
            disasm(compiler).splitlines()[-1].split(), ["8", "HALT"]
        )

    def test_forward_and_backward_patches(self):
        source = """i = 0
while i < 2:
    j = 0
    while j < 2:
        if i == j:
            print(i + j)
        else:
            print(-1)
        j = j + 1
    i = i + 1
"""
        program = Compiler().compile(parse(source))
        for index, instruction in enumerate(program.code):
            if instruction.op in ("JUMP_IF_FALSE", "JUMP_FWD"):
                self.assertTrue(
                    index < instruction.arg < len(program.code)
                )
            if instruction.op == "LOOP":
                self.assertTrue(0 <= instruction.arg < index)
        self.assertEqual(
            sum(ins.op == "LOOP" for ins in program.code), 2
        )
        self.assert_output(source, [0, -1, -1, 2])

    def test_order_and_assignments(self):
        self.assert_output(
            "a = 12; b = a; c = b - 3; print(c / 3); print(-c)",
            [3.0, -9],
        )

    def test_comparisons(self):
        self.assert_output(
            "print(2 == 2); print(2 != 2); print(2 < 3); "
            "print(2 <= 2); print(2 > 3); print(2 >= 2)",
            [True, False, True, True, False, True],
        )

    def test_runtime_errors_and_stack(self):
        with self.assertRaises(ZeroDivisionError):
            self.assert_output("print(1 / 0)", [])
        with self.assertRaises(NameError):
            self.assert_output("print(x)", [])
        compiler = Compiler()
        compiler.emit("LOAD_CONST", compiler.const_index(0))
        compiler.emit("HALT")
        with self.assertRaisesRegex(RuntimeError, "стек"):
            run(compiler)
        with self.assertRaisesRegex(RuntimeError, "без HALT"):
            run(Compiler())
        compiler = Compiler()
        compiler.emit("POP")
        with self.assertRaisesRegex(
            RuntimeError, "Неизвестная инструкция"
        ):
            run(compiler)

    def test_type_check_variant_14(self):
        source = "x: int = 2; x = x + 1; print(type_check(x, int))"
        code = Compiler().compile(parse(source))
        self.assertEqual(
            sum(item.op == "TYPE_CHECK" for item in code.code), 3
        )
        self.assert_output(source, [3])
        for bad in (
            "x: int = True",
            "x: float = 1",
            "x: int = 1; x = 1.5",
        ):
            with self.subTest(bad=bad), self.assertRaisesRegex(
                TypeError, "Ожидался тип"
            ):
                self.assert_output(bad, [])

    def test_typed_constant_pool(self):
        compiler = Compiler().compile(
            parse("print(1); print(1.0); print(True)")
        )
        self.assertEqual(
            [type(v) for v in compiler.consts], [int, float, bool]
        )

    def test_constant_folding(self):
        source = "print(2 * (3 + 4)); print(type_check(5, int))"
        plain = Compiler().compile(parse(source))
        folded = Compiler(True).compile(parse(source))
        self.assertLess(len(folded.code), len(plain.code))
        self.assertIn("TYPE_CHECK", [item.op for item in folded.code])
        self.assert_output(source, [14, 5], fold=True)
        with self.assertRaises(ZeroDivisionError):
            self.assert_output("print(1 / 0)", [], fold=True)

    def test_bauman_parser(self):
        source = (
            "программа Демо { x : целое = 2; x += 3; печать(x); } конец"
        )
        self.assert_output(source, [5])

    def test_50_generated_programs(self):
        random = Random(14)
        for index in range(50):
            start = random.randint(-10, 10)
            count = random.randint(0, 8)
            threshold = random.randint(0, 8)
            factor = random.randint(1, 9)
            expression = random.choice(
                [
                    f"total + {factor}",
                    f"total - {factor}",
                    f"total * {factor}",
                    f"total / {factor}",
                ]
            )
            source = f"""total = {start}
i = 0
while i < {count}:
    if i < {threshold}:
        total = {expression}
    else:
        total = total + i
    i = i + 1
print(total)
"""
            with self.subTest(program=index + 1):
                statements = parse(source)
                tree_output = []
                vm_output = []
                tree_variables = execute(statements, tree_output.append)
                vm_variables = run(
                    Compiler().compile(statements),
                    output=vm_output.append,
                )
                self.assertEqual(vm_output, tree_output)
                self.assertEqual(vm_variables, tree_variables)


if __name__ == "__main__":
    unittest.main(verbosity=2)
