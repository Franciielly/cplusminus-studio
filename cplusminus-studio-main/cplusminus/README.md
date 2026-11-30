# C+- Studio

O **C+- Studio** é uma interface gráfica desenvolvida em Python com Tkinter para a linguagem de programação C+-. Seu objetivo é facilitar a escrita, execução e visualização de programas, oferecendo um ambiente mais intuitivo para o aprendizado e a utilização da linguagem.

A interface complementa o interpretador C+-, permitindo que o usuário escreva seus códigos em um editor, execute os comandos e acompanhe os resultados sem precisar utilizar diretamente o terminal interativo.

## Funcionalidades

### Editor de código
- Área para escrever e editar programas na linguagem C+-.
- Execução do código diretamente pela interface.
- Possibilidade de limpar o conteúdo do editor.

### Execução e resultados
- Execução de programas utilizando o interpretador C+-.
- Exibição dos resultados dos comandos `mostrar(...)`.
- Apresentação da resolução passo a passo das expressões por meio de `explicar(...)`.
- Exibição de mensagens de erro léxicas, sintáticas, semânticas e de execução com posição no código.
- Área de saída independente do editor, com opção para limpar os resultados.

### Painel de variáveis
- Exibição das variáveis utilizadas durante a execução.
- Visualização dos nomes, valores e tipos das variáveis.
- Atualização do painel após a execução do programa.

## Tecnologias utilizadas

- **Python:** linguagem utilizada no desenvolvimento da interface e do interpretador.
- **Tkinter:** biblioteca utilizada para a construção da interface gráfica.
- **C+-:** linguagem de programação interpretada integrada à interface.

## Estrutura do projeto

```text
cplusminus-studio/
│
├── cplusminus/
│   ├── __init__.py
│   ├── ast_nodes.py
│   ├── errors.py
│   ├── evaluator.py
│   ├── lexer.py
│   ├── parser.py
│   └── repl.py
│
├── interface/
│   ├── __init__.py
│   └── app.py
│
├── tests/
│
├── examples/
│
└── README.md
```

*Observação: a estrutura acima representa a organização prevista do projeto. Ajuste os arquivos conforme a estrutura efetivamente publicada no repositório.*

## Requisitos

- Python 3.11 ou superior.
- Tkinter disponível na instalação do Python.
- Interpretador C+- presente no projeto.
- Nenhuma dependência externa adicional para a interface.

## Como executar

1. Baixe o projeto pelo GitHub, utilizando a opção **Code > Download ZIP**, e extraia os arquivos.
2. Abra o terminal na pasta raiz do projeto.
3. Execute o comando:

```bash
python -m interface.app
```

A janela do C+- Studio será aberta, permitindo escrever e executar programas.

## Exemplo de código

O exemplo abaixo demonstra a utilização de variáveis, operações matemáticas, exibição de resultados, explicação de expressões e estruturas condicionais.

```text
cria aluno = "Maria"
cria nota1 = 8
cria nota2 = 6
cria media = (nota1 + nota2) / 2

mostrar("Aluno: " + aluno)
mostrar("Media: " + media)

explicar((nota1 + nota2) / 2)

se media >= 7
    mostrar("Aprovado")
senao
    mostrar("Reprovado")
fim_se
```

Ao executar o programa, a interface apresenta os resultados na área de saída e as variáveis no painel correspondente.

## Tipo de domínio e análise semântica

A C+- possui o construtor `nota(expressão)`, que cria um valor do tipo `nota`. O argumento precisa ser numérico e o valor deve estar entre 0 e 10. Notas podem ser comparadas com outras notas, mas não somadas diretamente. Para calcular uma média, utilize os valores numéricos e, se necessário, converta o resultado em `nota(...)`.

Antes de executar um programa completo, o interpretador realiza análise semântica. Essa etapa detecta variáveis não declaradas, declarações duplicadas, atribuições a nomes inexistentes, condições não numéricas e incompatibilidades de tipos que podem ser determinadas estaticamente.

A C+- utiliza um ambiente global de variáveis. Declarações dentro de condicionais e laços não são consideradas garantidas fora deles, a menos que estejam presentes nos dois caminhos de um `se`/`senao`.

## Especificação

A especificação formal, incluindo gramática EBNF, tokens, regras semânticas e decisões de projeto, está em [`docs/especificacao.md`](docs/especificacao.md).

## Exemplos

Os três programas de demonstração estão em `examples/`:

```bash
python -m cplusminus --file examples/boletim.cpm
python -m cplusminus --file examples/repeticao.cpm
python -m cplusminus --file examples/textos_e_explicacao.cpm
```

## Estruturas de repetição

A linguagem também permite executar blocos de comandos utilizando `enquanto`.

```text
cria contador = 1

enquanto contador <= 3
    mostrar(contador)
    contador = contador + 1
fim_enquanto
```

## Testes automatizados

Para executar os testes do interpretador, utilize o comando na pasta raiz:

```bash
python -m unittest discover -s tests -v
```

## Análise semântica e erros posicionados

Ao carregar um arquivo `.cpm`, o interpretador analisa o programa inteiro antes de iniciar sua execução. Se houver um erro semântico, o programa é recusado e o diagnóstico informa o caminho do arquivo, a linha, a coluna e o trecho correspondente.

## Objetivo educacional

O C+- Studio busca tornar o contato com conceitos de programação mais acessível, oferecendo uma representação visual da execução dos programas.

A integração com o interpretador permite explorar conceitos como variáveis, expressões matemáticas, estruturas condicionais, repetição e avaliação de expressões, além de acompanhar os resultados produzidos pelo código.

O projeto possui finalidade educacional e complementa o desenvolvimento da linguagem C+-.

Para conferir a rejeição semântica, execute também o exemplo propositalmente inválido:

```bash
python -m cplusminus --file examples/erro_semantico_nota.cpm
```

Esse último comando deve terminar com erro e informar arquivo, linha e coluna, pois `nota(12)` está fora do intervalo permitido de 0 a 10.
