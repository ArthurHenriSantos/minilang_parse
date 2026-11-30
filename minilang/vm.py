class MaquinaVirtual:
    def __init__(self, codigo):
        self.codigo = codigo
        self.pilha = []
        self.memoria = {}
        self.pc = 0

    def executar(self):
        while self.pc < len(self.codigo):
            inst = self.codigo[self.pc]
            op = inst[0]
            self.pc += 1

            if op == "PUSH":
                self.pilha.append(inst[1])

            elif op == "LOAD":
                self.pilha.append(self.memoria[inst[1]])

            elif op == "STORE":
                self.memoria[inst[1]] = self.pilha.pop()

            elif op == "ADD":
                b = self.pilha.pop()
                a = self.pilha.pop()
                self.pilha.append(a + b)

            elif op == "SUB":
                a = self.pilha.pop()
                b = self.pilha.pop()
                self.pilha.append(a - b)

            elif op == "MUL":
                b = self.pilha.pop()
                a = self.pilha.pop()
                self.pilha.append(a * b)

            elif op == "DIV":
                a = self.pilha.pop()
                b = self.pilha.pop()
                if b == 0:
                    raise RuntimeError("Erro de execução: divisão por zero.")
                self.pilha.append(a // b)

            elif op == "PRINT":
                val = self.pilha.pop()
                if isinstance(val, bool):
                    print("true" if val else "false")
                else:
                    print(val)

            elif op == "HALT":
                break