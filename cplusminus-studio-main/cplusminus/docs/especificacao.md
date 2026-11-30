# Especificação da linguagem C+-

## 1. Propósito e público-alvo

A C+- é uma linguagem de programação pequena, interpretada e de finalidade educacional. Ela foi concebida para estudantes iniciantes que estão aprendendo conceitos fundamentais de programação, como variáveis, expressões, precedência de operadores, decisões e repetição. A linguagem procura apresentar esses conceitos com palavras-chave em português e comandos de saída simples, permitindo que o estudante concentre a atenção na lógica dos programas.

O domínio educacional também orienta o tipo próprio `nota`, que representa uma nota escolar numérica limitada ao intervalo de 0 a 10. Esse tipo permite expressar e verificar valores associados a atividades de avaliação, em vez de tratar toda nota como um número sem significado específico.

## 2. Programa de exemplo comentado

```text
# Cadastro simples e verificação de uma nota.
cria aluno = "Maria"          # Declara uma variável de texto.
cria nota_final = nota(8.5)    # Cria um valor do tipo nota (0 a 10).
mostrar("Aluno: " + aluno)    # Concatena e apresenta o nome.

se nota_final >= nota(7)      # Compara dois valores do tipo nota.
    mostrar("Aprovado")       # Executa quando a comparação é verdadeira.
senao
    mostrar("Reprovado")      # Executa no caso contrário.
fim_se
```

## 3. Construções principais

- `cria nome = expressão`: declara uma variável.
- `nome = expressão`: atualiza uma variável já declarada.
- `mostrar(expressão)`: apresenta um resultado.
- `explicar(expressão)`: apresenta etapas de redução de uma expressão.
- `se`, `senao` e `fim_se`: seleção condicional em bloco.
- `enquanto` e `fim_enquanto`: repetição enquanto a condição numérica for diferente de zero.
- `nota(expressão)`: constrói um valor do domínio educacional, desde que a expressão seja numérica e seu valor esteja entre 0 e 10.
- `#`: inicia um comentário que vai até o fim da linha.

O ambiente de variáveis é global: os blocos condicionais e de repetição não criam ambientes locais. A análise estática, entretanto, só considera garantidamente disponível após um `se` uma variável declarada nos dois caminhos (`se` e `senao`). Uma declaração feita dentro de um `enquanto` não é considerada garantida depois do laço, pois ele pode executar zero vezes. Variáveis podem receber valores de mais de um tipo ao longo do programa; a análise mantém os tipos possíveis para evitar rejeições indevidas quando o fluxo depende da execução.

## 4. Gramática em EBNF

A gramática abaixo descreve as construções de programa, comandos e expressões. Os blocos são delimitados por quebras de linha e palavras-chave de fechamento.

```ebnf
programa       = { comando } ;
comando        = declaracao | atribuicao | mostrar | explicar
               | condicional | repeticao | expressao ;
declaracao     = "cria" , identificador , "=" , expressao ;
atribuicao     = identificador , "=" , expressao ;
mostrar        = "mostrar" , "(" , expressao , ")" ;
explicar       = "explicar" , "(" , expressao , ")" ;
condicional    = "se" , expressao , quebra_linha , { comando }
                 , [ "senao" , quebra_linha , { comando } ] , "fim_se" ;
repeticao      = "enquanto" , expressao , quebra_linha , { comando }
                 , "fim_enquanto" ;
expressao      = comparacao ;
comparacao     = soma , { operador_comparacao , soma } ;
soma           = produto , { ( "+" | "-" ) , produto } ;
produto        = unario , { ( "*" | "/" ) , unario } ;
unario         = [ "+" | "-" ] , primario ;
primario       = numero | texto | identificador
               | "(" , expressao , ")"
               | "nota" , "(" , expressao , ")" ;
operador_comparacao = "==" | "!=" | "<" | "<=" | ">" | ">=" ;
identificador  = letra , { letra | digito | "_" } ;
numero         = digito , { digito } , [ "." , digito , { digito } ] ;
texto          = aspas , { caractere } , aspas ;
```

`quebra_linha`, `letra`, `digito`, `aspas` e `caractere` representam elementos léxicos. Os comentários iniciados por `#` são descartados pelo analisador léxico. A implementação atual também aceita comandos condicionais de uma linha por meio do parser de comandos.

## 5. Tabela de tokens

| Categoria | Exemplos | Descrição |
|---|---|---|
| Palavras-chave | `cria`, `mostrar`, `explicar` | Declaração e saída |
| Construtor de domínio | `nota(...)` | Constrói um valor do tipo `nota`; `nota` é reconhecido contextualmente pelo parser |
| Controle | `se`, `senao`, `fim_se` | Seleção condicional |
| Repetição | `enquanto`, `fim_enquanto` | Laço de repetição |
| Identificador | `aluno`, `nota1`, `total` | Nome de variável |
| Número | `10`, `8.5` | Literal numérico |
| Texto | `"Maria"`, `'Aprovado'` | Literal textual |
| Aritméticos | `+`, `-`, `*`, `/` | Operações aritméticas e concatenação com `+` |
| Relacionais | `==`, `!=`, `<`, `<=`, `>`, `>=` | Comparações |
| Atribuição | `=` | Declaração/atualização de variável |
| Agrupamento | `(`, `)` | Delimitação de expressões e chamadas |
| Comentário | `# comentário` | Texto ignorado até o fim da linha |

## 6. Verificação semântica

A C+- executa uma análise semântica estática depois da construção da árvore sintática e antes de executar o programa. A implementação foi escrita no próprio projeto, no módulo `cplusminus/semantic.py`, sem delegar essa etapa a uma biblioteca externa.

A análise verifica: (1) uso de variável antes da declaração; (2) declaração duplicada; (3) atribuição a nome não declarado; (4) compatibilidade conhecida dos operandos; (5) uso de condição não numérica; e (6) regras do tipo `nota`, incluindo argumento numérico e intervalo de 0 a 10 quando o valor pode ser calculado estaticamente. Quando o valor da nota depende de uma variável, o intervalo também é conferido pelo avaliador durante a construção do valor.

Programa aceito:

```text
cria nota_final = nota(8)
se nota_final >= nota(7)
    mostrar("Aprovado")
senao
    mostrar("Reprovado")
fim_se
```

Programa rejeitado antes da execução:

```text
cria nota_final = nota(12)
mostrar(nota_final)
```

Mensagem esperada: `Erro: caminho/arquivo.cpm:1:19: Uma nota deve estar entre 0 e 10`, com o cursor apontando para o início do construtor `nota` (a coluna exata é calculada a partir do arquivo). Para uma variável não declarada, a análise informa o nome e a posição do uso. Os diagnósticos de arquivo incluem caminho, linha e coluna.

## 7. Decisões de projeto

1. **Parser descendente recursivo escrito manualmente.** Foi escolhido para manter a implementação pequena e permitir acompanhar diretamente como a precedência é reconhecida. Um gerador de parser reduziria parte do código, mas acrescentaria uma ferramenta e uma camada de configuração que não eram necessárias para a gramática reduzida.
2. **Palavras-chave em português.** A escolha aproxima os comandos do vocabulário usado em sala de aula e reduz a barreira inicial para o público-alvo. A alternativa seria adotar palavras-chave em inglês, mais comuns em linguagens de uso geral, mas menos alinhadas ao objetivo didático local.
3. **Tipo `nota` em vez de tratar notas apenas como números.** O construtor explicita o domínio escolar e permite impor o intervalo de 0 a 10. A alternativa seria usar somente números, o que não distinguiria uma nota de qualquer outro valor numérico.

## 8. Construções consideradas e não incluídas

- **Funções definidas pelo usuário e recursão:** não foram incluídas para manter o foco nas estruturas fundamentais e reduzir a complexidade de escopo e chamadas.
- **Módulos e importação:** não foram incluídos porque a linguagem é pequena e os exemplos são executados como programas independentes.
- **Tratamento de exceções:** não foi incluído na sintaxe da linguagem; erros são apresentados pelo interpretador com diagnóstico e posição no código.

Essas construções permanecem fora do escopo desta versão, conforme a delimitação do projeto.
