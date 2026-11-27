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
- Exibição de mensagens de erro da linguagem quando ocorre algum problema durante a execução.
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

## Objetivo educacional

O C+- Studio busca tornar o contato com conceitos de programação mais acessível, oferecendo uma representação visual da execução dos programas.

A integração com o interpretador permite explorar conceitos como variáveis, expressões matemáticas, estruturas condicionais, repetição e avaliação de expressões, além de acompanhar os resultados produzidos pelo código.

O projeto possui finalidade educacional e complementa o desenvolvimento da linguagem C+-.
