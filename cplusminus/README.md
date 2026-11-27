# c+-

Linguagem interpretada, escrita em Python, com foco educacional no estudo de
expressões matemáticas e no funcionamento de um interpretador. O projeto
permite executar cálculos, armazenar valores em variáveis e acompanhar a
resolução de expressões com o comando `explicar(...)`.

A implementação é didática: separa análise léxica, análise sintática,
representação por Árvore Sintática Abstrata (AST) e avaliação. Não utiliza
`eval()` nem dependências externas.

> O nome `c+-` é o identificador usado neste repositório. Antes da publicação
> do artigo, o grupo deve confirmar a escolha do nome, pois existem linguagens
> anteriores com nomes semelhantes, como C--.

## Requisitos e instalação

- Python 3.11 ou superior.
- Nenhuma dependência externa.

Baixe/clique em Code > Download ZIP no GitHub, extraia o projeto e abra o
terminal na pasta que contém `cplusminus/` e `tests/`.

## Como executar

### Terminal interativo (REPL)

```console
python -m cplusminus
```

Exemplo:

```text
c+-> cria total = 2 + 3 * 4
c+-> mostrar(total)
14
c+-> explicar(2 + 3 * 4)
Resolucao passo a passo:
1. 3 * 4 = 12
2. 2 + 12 = 14
Resultado final: 14
c+-> total = total + 6
c+-> mostrar(total)
20
c+-> sair
```

O REPL mantém as variáveis durante a sessão. Linhas vazias e comentários são
ignorados. Use `sair`, Ctrl+C ou fim de entrada para encerrar.

### Executar uma expressão

```console
python -m cplusminus "2 + 3 * 4"
python -m cplusminus -- "-2 + 3"
```

O separador `--` permite informar expressões que começam com sinal de menos.

### Executar um arquivo

Crie um arquivo com extensão `.cpm`, por exemplo `aula.cpm`:

```text
# Calcula a media de duas notas
cria nota1 = 8
cria nota2 = 6
cria media = (nota1 + nota2) / 2

mostrar("Media: " + media)
explicar((nota1 + nota2) / 2)
```

Execute:

```console
python -m cplusminus --file aula.cpm
```

O arquivo é validado antes da execução. Erros de sintaxe impedem que os
comandos anteriores sejam executados parcialmente.

## Recursos da linguagem

### Valores e expressões

- Números inteiros: `0`, `12`, `345`.
- Números decimais: `0.5`, `3.14`.
- Textos entre aspas simples ou duplas: `"Ola"` ou `'Ola'`.
- Operadores aritméticos: `+`, `-`, `*`, `/`.
- Operadores de comparação: `==`, `!=`, `<`, `<=`, `>`, `>=`.
- Sinais unários: `-5`, `+3`, `-(2 + 4)`.
- Parênteses para agrupar expressões: `(2 + 3) * 4`.

A multiplicação e a divisão têm precedência sobre adição e subtração.
Operadores binários de mesma precedência são avaliados da esquerda para a
direita. Assim, `2 + 3 * 4` resulta em `14`, e `10 - 3 - 2` resulta em `5`.

A divisão `/` produz um número decimal (`7 / 2` resulta em `3.5`). Os valores
decimais usam o tipo `float` do Python; por isso, podem existir aproximações,
como em `0.1 + 0.2`.

### Variáveis

Declare uma variável com `cria`:

```text
cria total = 2 + 3 * 4
```

Atualize uma variável já existente com `=`:

```text
total = total + 6
mostrar(total)
```

Regras:
- `cria` só pode declarar um nome uma vez.
- Uma segunda declaração com o mesmo nome gera erro.
- `=` atualiza somente uma variável que já foi declarada.
- Usar uma variável inexistente gera erro.
- A declaração e a atribuição não exibem automaticamente seus valores.

### Exibição e explicação

`mostrar(expressao)` avalia e exibe o resultado:

```text
mostrar(2 + 3 * 4)
```

`explicar(expressao)` apresenta as operações intermediárias na ordem em que
são resolvidas:

```text
explicar(2 + 3 * 4)
```

Saída:

```text
Resolucao passo a passo:
1. 3 * 4 = 12
2. 2 + 12 = 14
Resultado final: 14
```

O comando usa a AST produzida pelo parser. A árvore representa a estrutura
da expressão e permite visitar primeiro os nós internos (por exemplo,
`3 * 4`) antes de apresentar a operação externa (`2 + 12`).

`explicar` e `mostrar` são palavras reservadas, não funções definidas pelo
usuário. Os parênteses delimitam a expressão que cada comando recebe.
`cria` é uma declaração e, por isso, usa a forma `cria nome = expressao`,
sem parênteses.

Se a expressão não tiver operadores, `explicar` informa que não há operações
intermediárias e apresenta o resultado final.

### Textos

O operador `+` concatena textos. Se um dos operandos for texto, os valores
são convertidos para texto:

```text
mostrar("Resultado: " + (2 + 3))
```

Saída:

```text
Resultado: 5
```

Os operadores `-`, `*` e `/` exigem números. Os escapes aceitos em textos
são `\\`, `\"`, `\'`, `\n`, `\r` e `\t`. Textos não podem atravessar linhas.

### Condicionais

A palavra `se` executa um comando quando a condição numérica é diferente de
zero. O valor `0` representa falso. Uma condição textual gera uma mensagem
de erro explicativa.

Forma de uma linha:

```text
cria idade = 20
se idade >= 18 mostrar("maior de idade")
```

Forma em bloco:

```text
se idade >= 18
    mostrar("maior de idade")
senao
    mostrar("menor de idade")
fim_se
```

Os blocos `se` podem ser aninhados. `senao` é opcional na forma em bloco.

### Repetição

`enquanto` repete um bloco enquanto sua condição numérica for diferente de
zero:

```text
cria contador = 1
enquanto contador <= 3
    mostrar(contador)
    contador = contador + 1
fim_enquanto
```

A condição é reavaliada a cada iteração. O interpretador limita o bloco a
10.000 repetições para evitar execução sem fim.

### Comentários

O caractere `#` inicia um comentário que vai até o fim da linha. Ele pode
aparecer sozinho ou depois de um comando:

```text
# Calcula o dobro
cria numero = 5
mostrar(numero * 2) # resultado: 10
```

O caractere `#` dentro de um texto entre aspas é tratado como parte do texto.

## Regras de tipos e erros

- `+` soma dois números ou concatena quando pelo menos um operando é texto.
- `-`, `*`, `/` e os sinais unários aceitam somente números.
- Comparações aceitam dois números ou dois textos; misturar os tipos gera
  erro da linguagem.
- Condições de `se` e `enquanto` devem ser numéricas.
- Divisão por zero gera erro explicativo.
- Declarar uma variável repetida ou usar/atualizar uma variável inexistente
  gera erro com orientação de correção.
- O interpretador informa a posição do erro quando ela está disponível.

Exemplos de decisões:

| Código | Comportamento |
|---|---|
| `7 / 2` | `3.5` |
| `"abc" + 2` | `"abc2"` |
| `"abc" - 2` | Erro: `-` exige números |
| `total = 5`, sem declaração anterior | Erro: declare `total` com `cria` |
| `cria total = 1` duas vezes | Erro: use `=` para atualizar |
| `1 < "dois"` | Erro: comparação entre tipos diferentes |
| `se "sim" mostrar(1)` | Erro: a condição precisa ser numérica |

## Gramática (EBNF simplificada)

```ebnf
programa      = { comando | comentario | linha_vazia } ;

comando       = declaracao
              | atribuicao
              | mostrar
              | explicar
              | condicional
              | repeticao
              | expressao ;

declaracao    = "cria", IDENTIFICADOR, "=", expressao ;
atribuicao    = IDENTIFICADOR, "=", expressao ;
mostrar       = "mostrar", "(", expressao, ")" ;
explicar      = "explicar", "(", expressao, ")" ;

condicional   = "se", expressao, comando
              | "se", expressao, nova_linha, { comando },
                [ "senao", nova_linha, { comando } ], "fim_se" ;

repeticao     = "enquanto", expressao, nova_linha,
                { comando }, "fim_enquanto" ;

expressao     = comparacao ;
comparacao    = adicao, { ("==" | "!=" | "<" | "<=" | ">" | ">="), adicao } ;
adicao        = termo, { ("+" | "-"), termo } ;
termo         = unario, { ("*" | "/"), unario } ;
unario        = ("+" | "-"), unario | primario ;
primario      = NUMERO | TEXTO | IDENTIFICADOR
              | "(", expressao, ")" ;

comentario    = "#", { qualquer_caractere_ate_fim_da_linha } ;
```

Identificadores começam com uma letra ASCII ou `_` e podem conter letras,
números e `_`. A gramática acima é uma descrição simplificada das construções
da linguagem; os detalhes de tokens e validação estão implementados no lexer
e no parser.

## Organização do interpretador

1. `lexer.py`: transforma o código em tokens e identifica palavras reservadas,
   números, textos, operadores e comentários.
2. `parser.py`: verifica a estrutura dos tokens e constrói a AST por descida
   recursiva.
3. `ast_nodes.py`: define os nós da AST, incluindo operações, variáveis,
   declaração, atribuição, exibição, explicação, condicionais e repetição.
4. `evaluator.py`: avalia expressões, executa comandos, mantém variáveis e
   produz a resolução passo a passo.
5. `repl.py`: implementa o terminal interativo, a execução de expressões e a
   leitura de arquivos `.cpm`.
6. `errors.py`: define os erros léxicos, sintáticos e de avaliação.

## Testes automatizados

Na pasta raiz do projeto, execute:

```console
python -m unittest discover -s tests -v
```

Os testes verificam análise léxica e sintática, precedência, associatividade,
variáveis, textos, comentários, resolução passo a passo, condicionais,
repetições, erros e execução no REPL e por arquivo.

## Limitações atuais

- Não há funções definidas pelo usuário.
- Não há entrada de dados interativa dentro de um programa.
- Não há tipos de dados declarados explicitamente.
- Não há frações exatas; números decimais seguem a representação `float`.
- Não há potenciação, raiz quadrada ou operador de resto.
- Não há operadores lógicos compostos (`e`, `ou`, `nao`).
- A linguagem foi desenvolvida para fins didáticos e não é uma sandbox para
  executar código não confiável.
