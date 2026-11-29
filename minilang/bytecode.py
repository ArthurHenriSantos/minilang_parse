OPS_ARITMETICOS = {
    "+": "ADD",
    "-": "SUB",
    "*": "MUL",
}

class GeradorBytecode:
    def __init__(self):
        self.codigo = []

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
            if inst.op == "ASSIGN":
                self.empilhar(inst.arg1)
                self.emitir("STORE", inst.dest)

            elif inst.op == "PRINT":
                self.empilhar(inst.arg1)
                self.emitir("PRINT")

            elif inst.op in OPS_ARITMETICOS:
                self.empilhar(inst.arg1)
                self.empilhar(inst.arg2)
                self.emitir(OPS_ARITMETICOS[inst.op])
                self.emitir("STORE", inst.dest)

        self.emitir("HALT")
        return self.codigo

    def imprimir(self):
        for i, inst in enumerate(self.codigo):
            if len(inst) == 1:
                print(f"  {i:03d}: {inst[0]}")
            else:
                val = inst[1]
                if isinstance(val, bool):
                    val = "true" if val else "false"
                print(f"  {i:03d}: {inst[0]} {val}")