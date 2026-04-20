import re
from enum import Enum, auto

class TokenType(Enum):
    # Keywords
    SELECT = auto()    # إختر
    ADD = auto()       # أضف
    DELETE = auto()    # إحذف
    UPDATE = auto()    # حدث
    IF = auto()        # إذا
    FOR = auto()       # لكل
    DISPLAY = auto()   # أعرض
    SET = auto()       # اجعل
    FROM = auto()      # من
    WHERE = auto()     # حيث
    
    # Symbols
    ID = auto()        # identifiers
    NUMBER = auto()    # integers/floats
    STRING = auto()    # "text"
    PLUS = auto()      # +
    MINUS = auto()     # -
    MUL = auto()       # *
    DIV = auto()       # /
    LPAREN = auto()    # (
    RPAREN = auto()    # )
    ASSIGN = auto()    # =
    COMMA = auto()     # ,
    GT = auto()        # >
    LT = auto()        # <
    NE = auto()        # !=
    EOF = auto()

KEYWORDS = {
    'إختر': TokenType.SELECT,
    'أضف': TokenType.ADD,
    'إحذف': TokenType.DELETE,
    'حدث': TokenType.UPDATE,
    'إذا': TokenType.IF,
    'لكل': TokenType.FOR,
    'أعرض': TokenType.DISPLAY,
    'اجعل': TokenType.SET,
    'من': TokenType.FROM,
    'حيث': TokenType.WHERE,
}

class Token:
    def __init__(self, type, value=None):
        self.type = type
        self.value = value

    def __repr__(self):
        return f"Token({self.type.name}, {repr(self.value)})"

class Lexer:
    def __init__(self, text):
        self.text = text
        self.pos = 0

    def error(self):
        raise ValueError(f"خطأ في الرمز عند الموقع {self.pos}")

    def get_tokens(self):
        tokens = []
        while self.pos < len(self.text):
            char = self.text[self.pos]

            if char.isspace():
                self.pos += 1
                continue

            if char.isdigit():
                tokens.append(self.number())
                continue

            if char == '"':
                tokens.append(self.string())
                continue

            # Arabic identifiers or keywords
            if char.isalpha() or char == '_':
                tokens.append(self.identifier())
                continue

            if char == '+':
                tokens.append(Token(TokenType.PLUS, '+'))
                self.pos += 1
                continue
            if char == '-':
                tokens.append(Token(TokenType.MINUS, '-'))
                self.pos += 1
                continue
            if char == '*':
                tokens.append(Token(TokenType.MUL, '*'))
                self.pos += 1
                continue
            if char == '/':
                tokens.append(Token(TokenType.DIV, '/'))
                self.pos += 1
                continue
            if char == '(':
                tokens.append(Token(TokenType.LPAREN, '('))
                self.pos += 1
                continue
            if char == ')':
                tokens.append(Token(TokenType.RPAREN, ')'))
                self.pos += 1
                continue
            if char == '=':
                tokens.append(Token(TokenType.ASSIGN, '='))
                self.pos += 1
                continue
            if char == ',':
                tokens.append(Token(TokenType.COMMA, ','))
                self.pos += 1
                continue
            if char == '>':
                tokens.append(Token(TokenType.GT, '>'))
                self.pos += 1
                continue
            if char == '<':
                tokens.append(Token(TokenType.LT, '<'))
                self.pos += 1
                continue
            if char == '!':
                if self.pos + 1 < len(self.text) and self.text[self.pos + 1] == '=':
                    tokens.append(Token(TokenType.NE, '!='))
                    self.pos += 2
                    continue

            self.error()

        tokens.append(Token(TokenType.EOF))
        return tokens

    def number(self):
        result = ''
        while self.pos < len(self.text) and (self.text[self.pos].isdigit() or self.text[self.pos] == '.'):
            result += self.text[self.pos]
            self.pos += 1
        return Token(TokenType.NUMBER, float(result) if '.' in result else int(result))

    def string(self):
        self.pos += 1 # skip "
        result = ''
        while self.pos < len(self.text) and self.text[self.pos] != '"':
            result += self.text[self.pos]
            self.pos += 1
        if self.pos >= len(self.text):
            self.error()
        self.pos += 1 # skip "
        return Token(TokenType.STRING, result)

    def identifier(self):
        result = ''
        # Use regex to match Arabic letters, letters, numbers, and underscores
        while self.pos < len(self.text):
            char = self.text[self.pos]
            if re.match(r'[\u0600-\u06FF\w]', char):
                result += char
                self.pos += 1
            else:
                break
        
        # Check if it's a keyword
        token_type = KEYWORDS.get(result, TokenType.ID)
        return Token(token_type, result)

if __name__ == "__main__":
    import sys
    # Force UTF-8 output if possible
    if sys.stdout.encoding != 'utf-8':
        try:
            from os import environ
            environ['PYTHONIOENCODING'] = 'utf-8'
        except:
            pass

    test_text = 'أعرض 5 + 10'
    lexer = Lexer(test_text)
    tokens = lexer.get_tokens()
    for token in tokens:
        print(f"{token.type.name}: {token.value}")
