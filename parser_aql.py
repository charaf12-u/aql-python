from lexer import TokenType

class ASTNode:
    pass

class NumberNode(ASTNode):
    def __init__(self, value):
        self.value = value
    def __repr__(self):
        return f"NumberNode({self.value})"

class BinOpNode(ASTNode):
    def __init__(self, left, op, right):
        self.left = left
        self.op = op
        self.right = right
    def __repr__(self):
        return f"BinOpNode({self.left}, {self.op.type.name}, {self.right})"

class StringNode(ASTNode):
    def __init__(self, value):
        self.value = value
    def __repr__(self):
        return f"StringNode('{self.value}')"

class IdNode(ASTNode):
    def __init__(self, name):
        self.name = name
    def __repr__(self):
        return f"IdNode({self.name})"

class SetNode(ASTNode):
    def __init__(self, name, expr):
        self.name = name
        self.expr = expr
    def __repr__(self):
        return f"SetNode({self.name}, {self.expr})"

class SelectNode(ASTNode):
    def __init__(self, columns, table, where_clause=None):
        self.columns = columns
        self.table = table
        self.where_clause = where_clause
    def __repr__(self):
        return f"SelectNode(columns={self.columns}, table={self.table}, where={self.where_clause})"

class ConditionNode(ASTNode):
    def __init__(self, left, op, right):
        self.left = left
        self.op = op
        self.right = right
    def __repr__(self):
        return f"ConditionNode({self.left}, {self.op.type.name}, {self.right})"

class DisplayNode(ASTNode):
    def __init__(self, expr):
        self.expr = expr
    def __repr__(self):
        return f"DisplayNode({self.expr})"

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def error(self):
        raise ValueError("خطأ في القواعد اللغوية")

    @property
    def current_token(self):
        return self.tokens[self.pos]

    def consume(self, expected_type):
        if self.current_token.type == expected_type:
            token = self.current_token
            self.pos += 1
            return token
        else:
            self.error()

    def parse(self):
        nodes = []
        while self.current_token.type != TokenType.EOF:
            nodes.append(self.statement())
        return nodes

    def statement(self):
        token = self.current_token
        if token.type == TokenType.DISPLAY:
            self.consume(TokenType.DISPLAY)
            return DisplayNode(self.expr())
        elif token.type == TokenType.SELECT:
            self.consume(TokenType.SELECT)
            columns = []
            if self.current_token.type == TokenType.MUL:
                self.consume(TokenType.MUL)
                columns = ['*']
            else:
                columns.append(self.consume(TokenType.ID).value)
                while self.current_token.type == TokenType.COMMA:
                    self.consume(TokenType.COMMA)
                    columns.append(self.consume(TokenType.ID).value)
            
            self.consume(TokenType.FROM)
            table_name = self.consume(TokenType.ID).value
            
            where_clause = None
            if self.current_token.type == TokenType.WHERE:
                self.consume(TokenType.WHERE)
                where_clause = self.condition()
            
            return SelectNode(columns, table_name, where_clause)
        return self.expr()

    def condition(self):
        left = self.expr()
        op = self.current_token
        if op.type in (TokenType.ASSIGN, TokenType.GT, TokenType.LT, TokenType.NE):
            self.consume(op.type)
            right = self.expr()
            return ConditionNode(left, op, right)
        self.error()

    def expr(self):
        node = self.term()
        while self.current_token.type in (TokenType.PLUS, TokenType.MINUS):
            op = self.current_token
            self.consume(op.type)
            node = BinOpNode(node, op, self.term())
        return node

    def term(self):
        node = self.factor()
        while self.current_token.type in (TokenType.MUL, TokenType.DIV):
            op = self.current_token
            self.consume(op.type)
            node = BinOpNode(node, op, self.factor())
        return node

    def factor(self):
        token = self.current_token
        if token.type == TokenType.NUMBER:
            self.consume(TokenType.NUMBER)
            return NumberNode(token.value)
        elif token.type == TokenType.STRING:
            self.consume(TokenType.STRING)
            return StringNode(token.value)
        elif token.type == TokenType.ID:
            self.consume(TokenType.ID)
            return IdNode(token.value)
        elif token.type == TokenType.LPAREN:
            self.consume(TokenType.LPAREN)
            node = self.expr()
            self.consume(TokenType.RPAREN)
            return node
        self.error()

if __name__ == "__main__":
    from lexer import Lexer
    text = "أعرض 5 + (10 * 2)"
    lexer = Lexer(text)
    tokens = lexer.get_tokens()
    parser = Parser(tokens)
    print(parser.parse())
