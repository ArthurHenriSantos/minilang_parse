import json
import sys
from minilang.lexer import Lexer
from minilang.parser import Parser, ParseError
from minilang.semantic import AnalisadorSemantico
from minilang.ri import GeradorRI
from minilang.bytecode import GeradorBytecode

def compilar(codigo):
    lexer = Lexer(codigo)
    tokens, erros_lex = lexer.scan_tokens()
    if erros_lex:
        return None, "lexico", erros_lex

    parser = Parser(tokens)
    ast = parser.parse()
    if isinstance(ast, ParseError):
        return None, "sintatico", [ast]

    sem = AnalisadorSemantico()
    sem.analisar(ast)
    if sem.diagnosticos:
        return None, "semantico", sem.diagnosticos

    ri = GeradorRI()
    ri.gerar(ast)

    bc = GeradorBytecode()
    artefato = bc.gerar(ri.instrucoes, ri.tipos)
    return artefato, None, []

if __name__ == "__main__":
    if len(sys.argv) < 4 or sys.argv[2] != "-o":
        print("Uso: python compilador.py <arquivo.min> -o <saida.bc>")
        sys.exit(1)

    with open(sys.argv[1], "r", encoding="utf-8") as f:
        codigo = f.read()

    artefato, fase, erros = compilar(codigo)
    if fase:
        print(f"Erro ({fase}):")
        for e in erros:
            print(" ", e)
        sys.exit(1)

    with open(sys.argv[3], "w", encoding="utf-8") as f:
        json.dump(artefato, f, indent=2)
    print("Compilado em", sys.argv[3])