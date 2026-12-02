import json
import sys

class ErroExecucao(Exception):
    pass

class MaquinaVirtual:
    def __init__(self, artefato, limite_passos=100000):
        self.codigo = artefato["instrucoes"]
        self.tipos_memoria = artefato["tipos_memoria"]
        self.mapa_origem = artefato.get("mapa_origem", {})
        self.limite_passos = limite_passos
        self.pilha = []
        self.memoria = [None] * len(self.tipos_memoria)
        self.pc = 0
        self.saidas = []

    def _erro(self, idx, msg):
        pos = self.mapa_origem.get(str(idx))
        if pos:
            raise ErroExecucao(f"Erro de execução [Linha {pos[0]}, Col {pos[1]}]: {msg}")
        raise ErroExecucao(f"Erro de execução [PC {idx}]: {msg}")

    def _pop(self, idx):
        if not self.pilha:
            self._erro(idx, "Pilha insuficiente.")
        return self.pilha.pop()

    def _checar_tipo(self, val, esperado, idx):
        if esperado == "bool" and not isinstance(val, bool):
            self._erro(idx, f"Tipo incompatível: esperado bool.")
        if esperado == "int" and (isinstance(val, bool) or not isinstance(val, int)):
            self._erro(idx, f"Tipo incompatível: esperado int.")

    def executar(self, imprimir=True):
        passos = 0
        while self.pc < len(self.codigo):
            passos += 1
            if passos > self.limite_passos:
                self._erro(self.pc, "Limite máximo de passos excedido.")

            idx = self.pc
            inst = self.codigo[idx]
            op = inst[0]
            self.pc += 1

            if op == "PUSH_INT":
                self._checar_tipo(inst[1], "int", idx)
                self.pilha.append(inst[1])

            elif op == "PUSH_BOOL":
                self._checar_tipo(inst[1], "bool", idx)
                self.pilha.append(inst[1])

            elif op == "LOAD":
                k = inst[1]
                if k < 0 or k >= len(self.memoria):
                    self._erro(idx, f"Posição de memória inválida: {k}.")
                if self.memoria[k] is None:
                    self._erro(idx, f"Leitura de posição não inicializada: {k}.")
                self.pilha.append(self.memoria[k])

            elif op == "STORE":
                k = inst[1]
                if k < 0 or k >= len(self.memoria):
                    self._erro(idx, f"Posição de memória inválida: {k}.")
                val = self._pop(idx)
                self._checar_tipo(val, self.tipos_memoria[k], idx)
                self.memoria[k] = val

            elif op in ("ADD", "SUB", "MUL", "DIV"):
                b = self._pop(idx)
                a = self._pop(idx)
                self._checar_tipo(a, "int", idx)
                self._checar_tipo(b, "int", idx)
                if op == "ADD":
                    self.pilha.append(a + b)
                elif op == "SUB":
                    self.pilha.append(a - b)
                elif op == "MUL":
                    self.pilha.append(a * b)
                elif op == "DIV":
                    if b == 0:
                        self._erro(idx, "Divisão por zero.")
                    q = abs(a) // abs(b)
                    if (a < 0) ^ (b < 0):
                        q = -q
                    self.pilha.append(q)

            elif op in ("LT", "LE", "GT", "GE"):
                b = self._pop(idx)
                a = self._pop(idx)
                self._checar_tipo(a, "int", idx)
                self._checar_tipo(b, "int", idx)
                if op == "LT": self.pilha.append(a < b)
                elif op == "LE": self.pilha.append(a <= b)
                elif op == "GT": self.pilha.append(a > b)
                elif op == "GE": self.pilha.append(a >= b)

            elif op in ("EQ", "NE"):
                b = self._pop(idx)
                a = self._pop(idx)
                if type(a) is not type(b):
                    self._erro(idx, "Comparação entre tipos diferentes.")
                self.pilha.append(a == b if op == "EQ" else a != b)

            elif op in ("AND", "OR"):
                b = self._pop(idx)
                a = self._pop(idx)
                self._checar_tipo(a, "bool", idx)
                self._checar_tipo(b, "bool", idx)
                self.pilha.append((a and b) if op == "AND" else (a or b))

            elif op == "JMP":
                dest = inst[1]
                if dest < 0 or dest >= len(self.codigo):
                    self._erro(idx, f"Destino de salto inválido: {dest}.")
                self.pc = dest

            elif op == "JMP_FALSE":
                cond = self._pop(idx)
                self._checar_tipo(cond, "bool", idx)
                if not cond:
                    dest = inst[1]
                    if dest < 0 or dest >= len(self.codigo):
                        self._erro(idx, f"Destino de salto inválido: {dest}.")
                    self.pc = dest

            elif op == "PRINT":
                val = self._pop(idx)
                texto = ("true" if val else "false") if isinstance(val, bool) else str(val)
                self.saidas.append(texto)
                if imprimir:
                    print(texto)

            elif op == "HALT":
                break

            else:
                self._erro(idx, f"Instrução inválida: {op}.")

        return self.saidas

def executar_arquivo(caminho):
    with open(caminho, "r", encoding="utf-8") as f:
        artefato = json.load(f)
    vm = MaquinaVirtual(artefato)
    return vm.executar()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python minilang/vm.py <arquivo.bc>")
        sys.exit(1)
    try:
        executar_arquivo(sys.argv[1])
    except ErroExecucao as e:
        print(e, file=sys.stderr)
        sys.exit(1)