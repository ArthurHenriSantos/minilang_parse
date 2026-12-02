import sys
from minilang.lexer import Lexer
from minilang.parser import Parser, ParseError
from minilang.ast import imprimir_ast
from minilang.semantic import AnalisadorSemantico
from minilang.ri import GeradorRI
from minilang.bytecode import GeradorBytecode
from minilang.vm import MaquinaVirtual, ErroExecucao

def main():
    if len(sys.argv) < 2:
        print("Uso: python main.py <arquivo.min>")
        return

    with open(sys.argv[1], "r", encoding="utf-8") as f:
        codigo = f.read()

    lexer = Lexer(codigo)
    tokens, erros_lex = lexer.scan_tokens()
    if erros_lex:
        print("--- Erros Léxicos ---")
        for e in erros_lex:
            print(f"[Linha {e.line}, Col {e.column}] {e.message}")
        return

    print("--- Tokens ---")
    for t in tokens:
        print(f'  {t.type.name}("{t.lexeme}") {t.line}:{t.column}')

    parser = Parser(tokens)
    ast = parser.parse()
    if isinstance(ast, ParseError):
        print(ast)
        return

    sem = AnalisadorSemantico()
    sem.analisar(ast)

    print("\n--- Tabelas de Símbolos ---")
    sem.imprimir_tabelas_simbolos()

    print("\n--- AST Anotada ---")
    imprimir_ast(ast)

    print("\n--- Diagnósticos Semânticos ---")
    if sem.diagnosticos:
        for d in sem.diagnosticos:
            print(f"[Linha {d.line}, Col {d.column}] {d.message}")
        return
    print("Nenhum erro semântico.")

    ri = GeradorRI()
    ri.gerar(ast)
    print("\n--- RI ---")
    ri.imprimir()

    bc = GeradorBytecode()
    artefato = bc.gerar(ri.instrucoes, ri.tipos)
    print("\n--- Bytecode ---")
    bc.imprimir()

    print("\n--- Execução ---")
    try:
        vm = MaquinaVirtual(artefato)
        vm.executar()
    except ErroExecucao as e:
        print(e)

if __name__ == "__main__":
    main()