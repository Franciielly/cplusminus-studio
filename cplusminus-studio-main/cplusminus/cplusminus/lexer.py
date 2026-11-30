
from dataclasses import dataclass

from .errors import LexerError


@dataclass(frozen=True)
class Token:
    kind: str
    text: str
    position: int


def tokenize(source: str, position_offset: int = 0) -> list[Token]:
    tokens: list[Token] = []
    position = 0
    while position < len(source):
        character = source[position]
        if character.isspace():
            position += 1
            continue

        # Comentarios começam com # e vão até o fim da linha.
        if character == "#":
            break

        if character in "=!<>":
            if position + 1 < len(source) and source[position + 1] == "=":
                op = character + "="
                tokens.append(Token(op, op, position + position_offset))
                position += 2
                continue
            if character == "!":
                raise LexerError("Caractere invalido: '!' solto (esperado '!=')", position + position_offset)
            tokens.append(Token(character, character, position + position_offset))
            position += 1
            continue

        if character in "+-*/()":
            tokens.append(Token(character, character, position + position_offset))
            position += 1
            continue

        if character in "\"'":
            quote = character
            start = position
            position += 1
            value: list[str] = []
            escapes = {
                "n": "\n",
                "r": "\r",
                "t": "\t",
                "\\": "\\",
                "\"": "\"",
                "'": "'",
            }
            while position < len(source) and source[position] != quote:
                character = source[position]
                if character in "\r\n":
                    raise LexerError("String nao pode atravessar linhas", position + position_offset)
                if character == "\\":
                    escape_position = position
                    position += 1
                    if position == len(source):
                        raise LexerError("Sequencia de escape incompleta", escape_position + position_offset)
                    escaped = source[position]
                    if escaped not in escapes:
                        raise LexerError(f"Sequencia de escape invalida: \\{escaped}", escape_position + position_offset)
                    value.append(escapes[escaped])
                else:
                    value.append(character)
                position += 1
            if position == len(source):
                raise LexerError("String sem aspas de fechamento", start + position_offset)
            position += 1
            tokens.append(Token("STRING", "".join(value), start + position_offset))
            continue

        if character.isascii() and (character.isalpha() or character == "_"):
            start = position
            position += 1
            while position < len(source) and source[position].isascii() and (
                source[position].isalnum() or source[position] == "_"
            ):
                position += 1
            text = source[start:position]
            kind = {
                "cria": "CREATE",
                "mostrar": "SHOW",
                "explicar": "EXPLAIN",
                "se": "IF",
                "senao": "ELSE",
                "fim_se": "END_IF",
                "enquanto": "WHILE",
                "fim_enquanto": "END_WHILE",
            }.get(text, "IDENTIFIER")

            tokens.append(Token(kind, text, start + position_offset))
            continue

        if character in "0123456789":
            start = position
            while position < len(source) and source[position] in "0123456789":
                position += 1
            if position < len(source) and source[position] == ".":
                position += 1
                decimal_start = position
                while position < len(source) and source[position] in "0123456789":
                    position += 1
                if position == decimal_start:
                    raise LexerError("Esperado um digito depois do ponto decimal", position + position_offset)
            tokens.append(Token("NUMBER", source[start:position], start + position_offset))
            continue

        raise LexerError(f"Caractere invalido: {character!r}", position + position_offset)

    tokens.append(Token("EOF", "", len(source) + position_offset))
    return tokens
