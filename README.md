# Compilador e Máquina Virtual - MiniLang

## Integrantes e Contribuições Individuais

- `Arthur Henrique dos Santos` (RA: 2018881) - Coordenação geral do projeto, organização das branches e integração entre todas as etapas do compilador e da VM; estruturação do lexer, `main.py`, `compilador.py` (compilação independente) e `bytecode.py` (serialização JSON); adequação às regras finais da linguagem (`AND`/`OR`, inicialização padrão na RI, impressão de tokens) e criação dos exemplos de teste.
- `Lucas Gabriel dos Santos Silva` (RA: 1996558) - Criação da estrutura base da AST (`ast.py`), integração da análise semântica no `main.py`, geração de RI para estruturas de controle (`if`, `else`, `while` e `for`), geração do artefato `.bc` de exemplo e implementação da suíte de testes automatizados (`tests/test_minilang.py`).
- `Victor Micheletti Gaspareto` (RA: 2018051) - Implementação do analisador semântico (`semantic.py`, com tabela de símbolos, escopos e verificação de tipos), estrutura inicial do gerador de RI para expressões/atribuições/saída e implementação da Máquina Virtual (`vm.py`) com leitura autônoma de bytecode, memória tipada e diagnósticos de execução.
- `Rafel Costa Honorio` (RA: 2018872) - Regras e precedência de operadores lógicos no parser, checagem de tipos lógicos na semântica e implementação das operações relacionais, lógicas e saltos no gerador de bytecode (`bytecode.py`).
- `José Monteiro Guedes Neto` (RA: 1994079) - Implementação de comparações, operações lógicas e instruções de salto na Máquina Virtual (`vm.py`) e documentação inicial de arquitetura e validação no README.
- `Aryane Caroline da Silva de Souza` (RA: 2013047) - Criação da estrutura inicial do analisador sintático (`parser.py` e classe `ParseError`) e implementação da base inicial da Máquina Virtual (`vm.py`).
- `Sofia Pereira Deniz` (RA: 2010932) - Implementação da impressão estruturada da AST (`imprimir_ast` em `ast.py`) e criação da estrutura inicial da Representação Intermediária (`ri.py`).
- `Jeniffer Scarpini Quintan` (RA: 1993338) - Métodos base de manipulação e consumo de tokens na classe `Parser`, correção de sombreamento de variáveis e saltos condicionais na RI (`ri.py`), e validação dos resultados do compilador e da VM.
---

## Sobre o Projeto

Este projeto implementa um compilador completo e uma máquina virtual de pilha (VM) para a **MiniLang estendida**.

- **Compilador:** faz a varredura manual do código-fonte (`.min`), executa análise léxica, análise sintática (AST), análise semântica (tabela de símbolos, escopos e tipos), gera a Representação Intermediária (RI) e traduz para bytecode serializado em JSON (`.bc`). Erros em qualquer fase bloqueiam a geração do bytecode e a execução.
- **Máquina Virtual:** lê o arquivo `.bc` de forma independente, sem depender do código-fonte, da AST ou dos módulos do compilador, executando as instruções com contador de programa (`pc`), pilha de operandos e memória tipada.

---

## Organização das Branches

O repositório possui 4 branches que registram a evolução das atividades ao longo da disciplina:

- **`main`**: primeiro trabalho (estrutura inicial do analisador léxico e do analisador sintático).
- **`repeticao-condicao`**: atividade passada em aula após o primeiro trabalho, adicionando estruturas de controle (`if/else`, `while`, `for`) e blocos delimitados por chaves.
- **`semantica`**: exercício solicitado em aula com a implementação da tabela de símbolos, controle de escopos, sombreamento e verificação de tipos — reaproveitado como base para o trabalho final.
- **`trabalho-final`**: versão final unificada com RI, geração de bytecode em JSON, VM independente, suíte de testes e documentação.

---

## Ambiente e Dependências

- **Linguagem:** Python 3.10 ou superior.
- **Dependências externas:** nenhuma (utiliza apenas `sys`, `json` e `unittest` da biblioteca padrão).
- Todos os comandos devem ser executados a partir da raiz do repositório, sem dependência de caminhos absolutos locais.

---

## Como Utilizar

### 1. Compilar um programa (gera o artefato `.bc`)
Compila o código-fonte e salva o bytecode serializado em JSON sem iniciar a VM:
```bash
python compilador.py examples/exemplo1_trabalhofinal.min -o examples/exemplo1_trabalhofinal.bc
```

### 2. Executar o bytecode separadamente na VM
Lê e executa apenas o arquivo `.bc` gerado, sem depender do compilador nem do arquivo `.min`:
```bash
python minilang/vm.py examples/exemplo1_trabalhofinal.bc
```

### 3. Compilar, inspecionar todas as etapas e executar (fluxo integrado)
Exibe tokens, tabelas de símbolos, AST anotada, diagnósticos semânticos, RI, bytecode e saída da VM da mesma compilação:
```bash
python main.py examples/exemplo1_trabalhofinal.min
```

### 4. Rodar a suíte de testes automatizados
Valida casos válidos, inválidos (léxicos, sintáticos, semânticos e de execução) e casos de fronteira:
```bash
python -m unittest discover tests
```

---

## O que Observar na Saída (Inspeção das Etapas)

Ao rodar `python main.py <arquivo.min>`, o terminal exibe cada etapa da compilação e execução em sequência. Para validar o funcionamento, observe os seguintes blocos:

1. **`--- Tokens ---`**: Lista todos os tokens reconhecidos pelo lexer na forma `CATEGORIA("lexema") linha:coluna`, encerrando exatamente com `EOF("")`. Palavras reservadas como `AND` e `OR` aparecem como tokens próprios, enquanto comentários e espaços são descartados.
2. **`--- Tabelas de Símbolos ---`**: Exibe o escopo `[Global]` e cada bloco interno (`[Bloco 1 (L...:C...)]`), listando as variáveis declaradas naquele escopo com seu tipo (`int` ou `bool`) e posição de declaração. Variáveis locais com o mesmo nome de uma externa aparecem isoladas em seu próprio bloco (sombreamento).
3. **`--- AST Anotada ---`**: Mostra a árvore sintática já validada semanticamente:
   - **Precedência e associatividade:** operações de maior precedência (`*`, `/`, `AND`) aparecem mais profundas na árvore do que `+`, `-` e `OR`. Sequências como `10 - 3 - 2` são agrupadas à esquerda.
   - **Vínculos e tipos:** cada uso de variável aponta para sua declaração (`Var(x -> decl L1:C5) : int`) e cada expressão exibe o tipo inferido (`: int` ou `: bool`).
   - **Estruturas de controle:** comandos `if/else`, `while` e `for` exibem a condição booleana e seus respectivos nós de `Bloco`.
4. **`--- Diagnósticos Semânticos ---`**: Exibe `Nenhum erro semântico.` em programas válidos. Caso haja variável não declarada, redeclaração no mesmo escopo ou incompatibilidade de tipos, lista todos os erros com linha e coluna e interrompe o processo antes da geração de RI e bytecode.
5. **`--- RI ---`**: Apresenta a Representação Intermediária linearizada em código de três endereços:
   - Toda declaração gera uma atribuição inicial padrão (`0` para `int` e `false` para `bool`).
   - Expressões compostas são quebradas em variáveis temporárias (`t1`, `t2`...).
   - Variáveis sombreadas em blocos internos recebem sufixo da linha (`x_L7`) para não sobrescrever a variável externa.
   - Estruturas `if/else` e `while` são traduzidas para rótulos (`L1:`, `L2:`) e desvios (`IF_FALSE ... GOTO` e `GOTO`).
6. **`--- Bytecode ---`**: Mostra as instruções finais da máquina de pilha numeradas (`000:`, `001:`...):
   - Constantes usam `PUSH_INT` e `PUSH_BOOL`; variáveis e temporários usam `LOAD k` e `STORE k` (com posições numéricas de memória).
   - Todos os rótulos da RI já aparecem resolvidos para índices absolutos de instrução nos saltos (`JMP` e `JMP_FALSE`), encerrando com `HALT`.
7. **`--- Execução ---`**: Exibe apenas a saída real produzida pelos comandos `print(...)` durante a execução na VM (inteiros em decimal e booleanos como `true` ou `false`, um valor por linha). Em caso de erro em tempo de execução (como divisão por zero), a VM interrompe e informa a linha e coluna de origem.

*(Teste de bloqueio: ao inserir qualquer erro léxico, sintático ou semântico em um arquivo `.min`, o compilador exibe o diagnóstico com linha e coluna e bloqueia imediatamente a geração do bytecode e a execução na VM.)*

---

## Formato do Bytecode (`.bc`)

O bytecode é serializado em JSON contendo quatro campos obrigatórios:

- **`versao`**: identifica a versão do formato de serialização (`"1.0"`).
- **`instrucoes`**: lista de instruções estruturadas (`PUSH_INT`, `PUSH_BOOL`, `LOAD`, `STORE`, `ADD`, `SUB`, `MUL`, `DIV`, `LT`, `LE`, `GT`, `GE`, `EQ`, `NE`, `AND`, `OR`, `JMP`, `JMP_FALSE`, `PRINT`, `HALT`) com saltos já resolvidos para índices numéricos.
- **`tipos_memoria`**: lista ordenada com o tipo (`"int"` ou `"bool"`) de cada posição de memória alocada para variáveis e temporários.
- **`mapa_origem`**: relaciona o índice de cada instrução à `[linha, coluna]` no código-fonte original, utilizado nos diagnósticos de erro em tempo de execução (como divisão por zero).

---

## Retrospectiva do Desenvolvimento

### Decisões de Projeto
- **Parser Descendente Recursivo:** Mantivemos a abordagem das atividades anteriores por mapear diretamente a gramática LL(1) da MiniLang. As camadas de precedência (`ou`, `e`, `igualdade`, `comparacao`, `soma`, `termo`, `fator`) garantem a ordem das operações, usando `while` para associatividade à esquerda e `if` em `igualdade`/`comparacao` para rejeitar encadeamentos como `1 < 2 < 3` e `true == false == false`.
- **Blocos obrigatórios com chaves (`{ }`):** Evita ambiguidade no `if/else` (*dangling else*) e facilita a abertura e o fechamento de escopos na análise semântica.
- **Separação de variáveis com sombreamento na RI:** Variáveis declaradas em escopos internos recebem identificadores distintos baseados na linha da declaração, evitando conflito com variáveis externas de mesmo nome na memória linear da VM.
- **Inicialização padrão na RI:** Toda declaração emite uma atribuição inicial (`0` para `int`, `false` para `bool`), garantindo também a reinicialização correta quando uma variável é declarada dentro de um laço `while`.
- **Bytecode em JSON:** Escolhido por ser legível para inspeção e fácil de serializar e ler sem bibliotecas externas, mantendo a VM independente do compilador.
- **Divisão inteira truncada para zero:** Implementada na VM com aritmética inteira (`abs(a) // abs(b)` com ajuste de sinal), sem conversão para ponto flutuante, para respeitar a semântica da linguagem com números negativos.

### Dificuldades Encontradas
- **Ordem dos operandos na pilha da VM:** Inicialmente, `SUB` e `DIV` retiravam os operandos na ordem invertida, alterando o resultado de `a - b` e `a / b`. O problema foi resolvido retirando primeiro o operando da direita (`b`) e depois o da esquerda (`a`).
- **Resolução de saltos e rótulos:** Durante a tradução da RI para bytecode, houve um erro de deslocamento (+1) no cálculo do índice dos rótulos e ausência do `GOTO` ao final do ramo verdadeiro no `if/else`.
- **Adaptação das fases anteriores:** Foi necessário revisar o lexer e o parser herdados das entregas anteriores para migrar os operadores lógicos (`&&`/`||` para `AND`/`OR`), bloquear comparações encadeadas e garantir avaliação sem curto-circuito em `AND` e `OR`.

### Possíveis Melhorias
- Adicionar otimizações sobre a RI, como dobramento de constantes (*constant folding*) e eliminação de código morto.
- Implementar recuperação de erros no parser para relatar múltiplos erros sintáticos em uma única compilação.
- Expandir a linguagem no futuro com suporte a funções, chamadas com parâmetros e quadros de pilha (*call frames*).