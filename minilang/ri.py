from minilang.ast import Programa, Declaracao, Atribuicao, Saida, Binaria, Inteiro, Booleano, Variavel, Bloco, Se, Enquanto, Para

class Instrucao:
    def __init__(self, op, arg1=None, arg2=None, dest=None, line=None, column=None):
        self.op = op
        self.arg1 = arg1
        self.arg2 = arg2
        self.dest = dest
        self.line = line
        self.column = column

    def _fmt(self, val):
        if isinstance(val, bool):
            return "true" if val else "false"
        return str(val)

    def __str__(self):
        if self.op == "LABEL":
            return f"{self.dest}:"
        if self.op == "GOTO":
            return f"GOTO {self.dest}"
        if self.op == "IF_FALSE":
            return f"IF_FALSE {self._fmt(self.arg1)} GOTO {self.dest}"
        if self.op == "ASSIGN":
            return f"{self.dest} = {self._fmt(self.arg1)}"
        if self.op == "PRINT":
            return f"PRINT {self._fmt(self.arg1)}"
        return f"{self.dest} = {self._fmt(self.arg1)} {self.op} {self._fmt(self.arg2)}"


class GeradorRI:
    def __init__(self):
        self.instrucoes = []
        self.tipos = {}
        self.temp_count = 0
        self.label_count = 0

    def novo_temp(self, tipo):
        self.temp_count += 1
        nome = f"t{self.temp_count}"
        self.tipos[nome] = tipo
        return nome

    def novo_label(self):
        self.label_count += 1
        return f"L{self.label_count}"

    def nome_var(self, simbolo, nome):
        if simbolo and simbolo.escopo != "Global":
            return f"{simbolo.nome}_L{simbolo.linha}"
        return nome

    def emitir(self, op, arg1=None, arg2=None, dest=None, line=None, column=None):
        self.instrucoes.append(Instrucao(op, arg1, arg2, dest, line, column))

    def gerar(self, no):
        if isinstance(no, Programa):
            for cmd in no.comandos:
                self.gerar(cmd)

        elif isinstance(no, Bloco):
            for cmd in no.comandos:
                self.gerar(cmd)

        elif isinstance(no, Declaracao):
            dest = self.nome_var(no.simbolo, no.nome)
            self.tipos[dest] = no.tipo
            valor_padrao = 0 if no.tipo == "int" else False
            self.emitir("ASSIGN", valor_padrao, None, dest, no.line, no.column)

        elif isinstance(no, Atribuicao):
            val = self.gerar_expr(no.expressao)
            dest = self.nome_var(no.simbolo, no.nome)
            self.emitir("ASSIGN", val, None, dest, no.line, no.column)

        elif isinstance(no, Saida):
            val = self.gerar_expr(no.expressao)
            self.emitir("PRINT", val, None, None, no.line, no.column)

        elif isinstance(no, Se):
            cond = self.gerar_expr(no.condicao)
            if no.bloco_else:
                lbl_else = self.novo_label()
                lbl_fim = self.novo_label()
                self.emitir("IF_FALSE", cond, None, lbl_else, no.line, no.column)
                self.gerar(no.bloco_if)
                self.emitir("GOTO", None, None, lbl_fim, no.line, no.column)
                self.emitir("LABEL", None, None, lbl_else)
                self.gerar(no.bloco_else)
                self.emitir("LABEL", None, None, lbl_fim)
            else:
                lbl_fim = self.novo_label()
                self.emitir("IF_FALSE", cond, None, lbl_fim, no.line, no.column)
                self.gerar(no.bloco_if)
                self.emitir("LABEL", None, None, lbl_fim)

        elif isinstance(no, Enquanto):
            lbl_inicio = self.novo_label()
            lbl_fim = self.novo_label()
            self.emitir("LABEL", None, None, lbl_inicio)
            cond = self.gerar_expr(no.condicao)
            self.emitir("IF_FALSE", cond, None, lbl_fim, no.line, no.column)
            self.gerar(no.bloco)
            self.emitir("GOTO", None, None, lbl_inicio, no.line, no.column)
            self.emitir("LABEL", None, None, lbl_fim)

        elif isinstance(no, Para):
            self.gerar(no.inicializacao)
            lbl_inicio = self.novo_label()
            lbl_fim = self.novo_label()
            self.emitir("LABEL", None, None, lbl_inicio)
            cond = self.gerar_expr(no.condicao)
            self.emitir("IF_FALSE", cond, None, lbl_fim, no.line, no.column)
            self.gerar(no.bloco)
            self.gerar(no.incremento)
            self.emitir("GOTO", None, None, lbl_inicio, no.line, no.column)
            self.emitir("LABEL", None, None, lbl_fim)

    def gerar_expr(self, expr):
        if isinstance(expr, Inteiro):
            return expr.valor

        if isinstance(expr, Booleano):
            return expr.valor

        if isinstance(expr, Variavel):
            return self.nome_var(expr.simbolo, expr.nome)

        if isinstance(expr, Binaria):
            esq = self.gerar_expr(expr.esquerda)
            dir = self.gerar_expr(expr.direita)
            temp = self.novo_temp(expr.tipo_inferido)
            self.emitir(expr.operador, esq, dir, temp, expr.line, expr.column)
            return temp

        return None

    def imprimir(self):
        for inst in self.instrucoes:
            if inst.op == "LABEL":
                print(f"{inst}")
            else:
                print(f"  {inst}")