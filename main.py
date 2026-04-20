import sys
from lexer import Lexer
from parser_aql import Parser
from interpreter import Interpreter

def run(text, interpreter):
    lexer = Lexer(text)
    try:
        tokens = lexer.get_tokens()
        parser = Parser(tokens)
        ast_nodes = parser.parse()
        for node in ast_nodes:
            interpreter.visit(node)
    except Exception as e:
        print(f"خطأ: {e}")

def main():
    interpreter = Interpreter()
    
    if len(sys.argv) > 1:
        filename = sys.argv[1]
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                text = f.read()
                run(text, interpreter)
        except FileNotFoundError:
            print(f"خطأ: الملف '{filename}' غير موجود")
        return

    print("مرحباً بك في لغة عقل (AQL)")
    print("اكتب 'خروج' لإغلاق البرنامج")
    
    while True:
        try:
            text = input("عقل >>> ")
            if text.strip() == "خروج":
                break
            if not text.strip():
                continue
            run(text, interpreter)
        except EOFError:
            break
        except KeyboardInterrupt:
            print("\nوداعاً!")
            break

if __name__ == "__main__":
    # Ensure UTF-8 for Windows
    if sys.platform == "win32":
        import os
        os.system('chcp 65001 > nul')
    main()
