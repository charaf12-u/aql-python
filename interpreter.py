from parser_aql import NumberNode, BinOpNode, DisplayNode, StringNode, IdNode, SetNode, SelectNode, ConditionNode, ASTNode
from lexer import TokenType

class Interpreter:
    def __init__(self):
        self.variables = {}
        self.tables = {
            'الموظفين': [
                {'الإسم': 'أحمد', 'العمر': 25, 'المدينة': 'الدار البيضاء'},
                {'الإسم': 'سامي', 'العمر': 30, 'المدينة': 'الرباط'},
                {'الإسم': 'ليلى', 'العمر': 22, 'المدينة': 'طنجة'},
                {'الإسم': 'ياسين', 'العمر': 35, 'المدينة': 'أكادير'},
            ]
        }

    def visit(self, node):
        method_name = f'visit_{type(node).__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        raise Exception(f'No visit_{type(node).__name__} method')

    def visit_NumberNode(self, node):
        return node.value

    def visit_StringNode(self, node):
        return node.value

    def visit_IdNode(self, node):
        if node.name in self.variables:
            return self.variables[node.name]
        raise Exception(f"المتغير '{node.name}' غير معرف")

    def visit_SetNode(self, node):
        value = self.visit(node.expr)
        self.variables[node.name] = value
        return value

    def visit_BinOpNode(self, node):
        left = self.visit(node.left)
        right = self.visit(node.right)
        
        if node.op.type == TokenType.PLUS:
            if isinstance(left, str) or isinstance(right, str):
                return str(left) + str(right)
            return left + right
        elif node.op.type == TokenType.MINUS:
            return left - right
        elif node.op.type == TokenType.MUL:
            return left * right
        elif node.op.type == TokenType.DIV:
            return left / right

    def visit_ConditionNode(self, node, context_row=None):
        # We need context_row to resolve IDs from the table row
        old_vars = self.variables.copy()
        if context_row:
            self.variables.update(context_row)
        
        try:
            left = self.visit(node.left)
            right = self.visit(node.right)
            
            if node.op.type == TokenType.ASSIGN: return left == right
            if node.op.type == TokenType.GT: return left > right
            if node.op.type == TokenType.LT: return left < right
            if node.op.type == TokenType.NE: return left != right
        finally:
            self.variables = old_vars
        return False

    def visit_SelectNode(self, node):
        if node.table not in self.tables:
            raise Exception(f"الجدول '{node.table}' غير موجود")
        
        table_data = self.tables[node.table]
        filtered_data = []
        
        for row in table_data:
            if node.where_clause:
                if self.visit_ConditionNode(node.where_clause, row):
                    filtered_data.append(row)
            else:
                filtered_data.append(row)
        
        # Projection
        results = []
        for row in filtered_data:
            if '*' in node.columns:
                results.append(row)
            else:
                new_row = {col: row[col] for col in node.columns if col in row}
                results.append(new_row)
        
        # Display results
        if not results:
            print("لا توجد نتائج")
        else:
            for res in results:
                print(res)
        return results

    def visit_DisplayNode(self, node):
        value = self.visit(node.expr)
        print(value)
        return value

if __name__ == "__main__":
    from lexer import Lexer
    from parser_aql import Parser
    text = "أعرض 5 + (10 * 2)"
    lexer = Lexer(text)
    tokens = lexer.get_tokens()
    parser = Parser(tokens)
    ast = parser.parse()
    
    interpreter = Interpreter()
    interpreter.visit(ast)
