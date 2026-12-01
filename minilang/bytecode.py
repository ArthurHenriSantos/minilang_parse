OPS_BINARIOS = {
    "+": "ADD",
    "-": "SUB",
    "*": "MUL",
    "/": "DIV",
    "<": "LT",
    "<=": "LE",
    ">": "GT",
    ">=": "GE",
    "==": "EQ",
    "!=": "NEQ",
    "&&": "AND",
    "||": "OR",
}

class GeradorBytecode:
    def __init__(self):
        self.codigo = []
        self.labels = {}

    def emitir(self, opcode, arg=None):
        if arg is None:
            self.codigo.append((opcode,))
        else:
            self.codigo.append((opcode, arg))

    def empilhar(self, operando):
        if isinstance(operando, bool) or isinstance(operando, int):
            self.emitir("PUSH", operando)
        else:
            self.emitir("LOAD", operando)

    def gerar(self, instrucoes_ri):
        for inst in instrucoes_ri:
            if inst.op == "LABEL":
                self.labels[inst.dest] = len(self.codigo)

            elif inst.op == "GOTO":
                self.emitir("JMP", inst.dest)

            elif inst.op == "IF_FALSE":
                self.empilhar(inst.arg1)
                self.emitir("JMP_FALSE", inst.dest)

            elif inst.op == "ASSIGN":
                self.empilhar(inst.arg1)
                self.emitir("STORE", inst.dest)

            elif inst.op == "PRINT":
                self.empilhar(inst.arg1)
                self.emitir("PRINT")

            elif inst.op in OPS_BINARIOS:
                self.empilhar(inst.arg1)
                self.empilhar(inst.arg2)
                self.emitir(OPS_BINARIOS[inst.op])
                self.emitir("STORE", inst.dest)

        self.emitir("HALT")
        self.resolver_labels()
        return self.codigo

    def resolver_labels(self):
        for i, inst in enumerate(self.codigo):
            if inst[0] in ("JMP", "JMP_FALSE"):
                destino = self.labels[inst[1]]
                self.codigo[i] = (inst[0], destino)

    def imprimir(self):
        for i, inst in enumerate(self.codigo):
            if len(inst) == 1:
                print(f"  {i:03d}: {inst[0]}")
            else:
                val = inst[1]
                if isinstance(val, bool):
                    val = "true" if val else "false"
                print(f"  {i:03d}: {inst[0]} {val}")