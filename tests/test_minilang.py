import unittest
from compilador import compilar
from minilang.vm import MaquinaVirtual, ErroExecucao

def executar_fonte(codigo):
    artefato, fase, erros = compilar(codigo)
    if fase:
        return None, fase, erros
    vm = MaquinaVirtual(artefato)
    return vm.executar(imprimir=False), None, []

class TestesMiniLang(unittest.TestCase):
    def test_aritmetica(self):
        self.assertEqual(executar_fonte("print(2 + 3 * 4);")[0], ["14"])
        self.assertEqual(executar_fonte("print((2 + 3) * 4);")[0], ["20"])
        self.assertEqual(executar_fonte("print(10 - 3 - 2);")[0], ["5"])
        self.assertEqual(executar_fonte("print((0 - 7) / 2);")[0], ["-3"])

    def test_logica_e_comparacao(self):
        self.assertEqual(executar_fonte("print(true OR false AND false);")[0], ["true"])
        self.assertEqual(executar_fonte("print((true OR false) AND false);")[0], ["false"])
        self.assertEqual(executar_fonte("print(1 < 2 == true);")[0], ["true"])

    def test_padrao_e_vazio(self):
        self.assertEqual(executar_fonte("int x; bool b; print(x); print(b);")[0], ["0", "false"])
        self.assertEqual(executar_fonte("// comentario\n")[0], [])

    def test_escopo_e_laco(self):
        prog = """
        int x;
        x = 7;
        {
            print(x);
            bool x;
            x = true;
            print(x);
        }
        print(x);
        """
        self.assertEqual(executar_fonte(prog)[0], ["7", "true", "7"])

        laco = """
        int i;
        i = 0;
        while (i < 2) {
            int k;
            k = k + 1;
            print(k);
            i = i + 1;
        }
        """
        self.assertEqual(executar_fonte(laco)[0], ["1", "1"])

    def test_invalidos(self):
        self.assertEqual(executar_fonte("@x")[1], "lexico")
        self.assertEqual(executar_fonte("print(2 +);")[1], "sintatico")
        self.assertEqual(executar_fonte("if (true) print(1);")[1], "sintatico")
        self.assertEqual(executar_fonte("int x = 2;")[1], "sintatico")
        self.assertEqual(executar_fonte("print(-7);")[1], "sintatico")
        self.assertEqual(executar_fonte("print(1 < 2 < 3);")[1], "sintatico")
        self.assertEqual(executar_fonte("print(true == false == false);")[1], "sintatico")

        _, fase, erros = executar_fonte("z = y + 1;")
        self.assertEqual(fase, "semantico")
        self.assertEqual(len(erros), 2)

    def test_execucao_erros(self):
        with self.assertRaises(ErroExecucao):
            executar_fonte("print(1 / 0);")

        with self.assertRaises(ErroExecucao):
            executar_fonte("print(false AND (1 / 0 > 0));")

        self.assertEqual(executar_fonte("if (false) { print(1 / 0); }")[0], [])

if __name__ == "__main__":
    unittest.main()