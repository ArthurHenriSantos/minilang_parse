import json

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
    "!=": "NE",
    "AND": "AND",
    "OR": "OR",
}

class GeradorBytecode:
    def __init__(self):
        self.codigo = []
        self.labels = {}
        self.enderecos = {}
        self.tipos_memoria = []
        self.mapa_origem = {}

    def alocar(self, nome, tipos_ri):
        if nome not in self.enderecos:
            idx = len(self.tipos_memoria)
            self.enderecos[nome] = idx
            self.tipos_memoria.append(tipos_ri.get(nome, "int"))
        return self.enderecos[nome]

    def emitir(self, opcode, arg=None, line=None, column=None):
        idx = len(self.codigo)
        if arg is None:
            self.codigo.append([opcode])
        else:
            self.codigo.append([opcode, arg])
        if line is not None and column is not None:
            self.mapa_origem[str(idx)] = [line, column]

    def empilhar(self, operando, tipos_ri, line=None, column=None):
        if isinstance(operando, bool):
            self.emitir("PUSH_BOOL", operando, line, column)
        elif isinstance(operando, int):
            self.emitir("PUSH_INT", operando, line, column)
        else:
            pos = self.alocar(operando, tipos_ri)
            self.emitir("LOAD", pos, line, column)

    def gerar(self, instrucoes_ri, tipos_ri):
        for inst in instrucoes_ri:
            if inst.op == "LABEL":
                self.labels[inst.dest] = len(self.codigo)

            elif inst.op == "GOTO":
                self.emitir("JMP", inst.dest, inst.line, inst.column)

            elif inst.op == "IF_FALSE":
                self.empilhar(inst.arg1, tipos_ri, inst.line, inst.column)
                self.emitir("JMP_FALSE", inst.dest, inst.line, inst.column)

            elif inst.op == "ASSIGN":
                self.empilhar(inst.arg1, tipos_ri, inst.line, inst.column)
                pos = self.alocar(inst.dest, tipos_ri)
                self.emitir("STORE", pos, inst.line, inst.column)

            elif inst.op == "PRINT":
                self.empilhar(inst.arg1, tipos_ri, inst.line, inst.column)
                self.emitir("PRINT", None, inst.line, inst.column)

            elif inst.op in OPS_BINARIOS:
                self.empilhar(inst.arg1, tipos_ri, inst.line, inst.column)
                self.empilhar(inst.arg2, tipos_ri, inst.line, inst.column)
                self.emitir(OPS_BINARIOS[inst.op], None, inst.line, inst.column)
                pos = self.alocar(inst.dest, tipos_ri)
                self.emitir("STORE", pos, inst.line, inst.column)

        self.emitir("HALT")
        self.resolver_labels()
        return self.artefato()

    def resolver_labels(self):
        for i, inst in enumerate(self.codigo):
            if inst[0] in ("JMP", "JMP_FALSE"):
                destino = self.labels[inst[1]]
                self.codigo[i] = [inst[0], destino]

    def artefato(self):
        return {
            "versao": "1.0",
            "instrucoes": self.codigo,
            "tipos_memoria": self.tipos_memoria,
            "mapa_origem": self.mapa_origem,
        }

    def salvar(self, caminho):
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump(self.artefato(), f, indent=2)

    def imprimir(self):
        for i, inst in enumerate(self.codigo):
            if len(inst) == 1:
                print(f"  {i:03d}: {inst[0]}")
            else:
                val = inst[1]
                if isinstance(val, bool):
                    val = "true" if val else "false"
                print(f"  {i:03d}: {inst[0]} {val}")