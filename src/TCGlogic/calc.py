from enum import Enum, auto
from dataclasses import dataclass

class TokenType(Enum):
    NUM = auto()
    ADD = '+'
    SUB = '-'
    MUL = 'x'
    DIV = ':'
    LP = '('
    RP = ')'
    FUNC = 'FUNC'
    CALL = 'CALL'
    SEP = ',' 

    
@dataclass
class Token:
    token: TokenType
    value: int|str = None
    
    def __repr__(self):
        return f'{self.value}' if self.token in {TokenType.NUM, TokenType.FUNC} else f'{self.token.value}'

def parse(string: str):
    gather: list[Token] = []
    current = ''
    let_type = 0
    for s in string:
        if s in '0123456789':
            if not current:
                let_type = 0
            current += s
        elif s in 'qwertyuiopasdfghjklzxcvbnm':
            let_type = 1
            current += s
        elif s == ' ':
            pass

        else:
            match s:
                case '+':
                    if current:gather.append(Token(TokenType.NUM, int(current)))
                    gather.append(Token(TokenType.ADD, 1))
                    current = ''
                case '-':
                    if current:gather.append(Token(TokenType.NUM, int(current)))
                    gather.append(Token(TokenType.SUB, 1))
                    current = ''
                case '*':
                    if current:gather.append(Token(TokenType.NUM, int(current)))
                    gather.append(Token(TokenType.MUL, 2))
                    current = ''
                case '/':
                    if current:gather.append(Token(TokenType.NUM, int(current)))
                    gather.append(Token(TokenType.DIV, 2))
                    current = ''
                case '(':
                    if let_type == 1:
                        gather.append(Token(TokenType.FUNC, current))
                        gather.append(Token(TokenType.CALL, 10))
                    gather.append(Token(TokenType.LP, -15))
                    current = ''
                case ')':
                    if current:gather.append(Token(TokenType.NUM, int(current)))
                    gather.append(Token(TokenType.RP, 5))
                    current = ''
                case ',':
                    if current:gather.append(Token(TokenType.NUM, int(current)))
                    gather.append(Token(TokenType.SEP, -10))
                    current = ''
    if current:
        gather.append(Token(TokenType.NUM, int(current)))
    return gather

def expretion_to_rpn(string: str):
    tokens = parse(string)
    RPN: list[Token] = []
    stack: list[Token] = []
    print(' '.join([str(i) for i in tokens]))
    for token in tokens:
        if token.token in {TokenType.NUM, TokenType.FUNC}:
            RPN.append(token)
        elif token.token == TokenType.LP:
            stack.append(token)
        elif token.token == TokenType.RP:
            t = stack.pop()
            while t.token != TokenType.LP:
                RPN.append(t)
                t = stack.pop()
        else:
            while stack and (token.value <= stack[-1].value):
                RPN.append(stack.pop())
            stack.append(token)
    while stack:
        RPN.append(stack.pop())
    return RPN
    
def calc(expresion: str, context: dict = {}):
    RPN: list[Token] = expretion_to_rpn(expresion)
    print(RPN)
    stack = []
    for token in RPN:
        match token.token:
            case TokenType.NUM:
                stack.append(token.value)
            case TokenType.ADD:
                second = stack.pop()
                first = stack.pop()
                stack.append(first + second)                
            case TokenType.SUB:
                second = stack.pop()
                first = stack.pop()
                stack.append(first - second) 
            case TokenType.MUL:
                second = stack.pop()
                first = stack.pop()
                stack.append(first * second) 
            case TokenType.DIV:
                second = stack.pop()
                first = stack.pop()
                stack.append(first / second)
            case TokenType.FUNC:
                stack.append(token.value)
            case TokenType.CALL:
                second = stack.pop()
                first = stack.pop()
                stack.append(context[first](second))
            case TokenType.SEP:
                second = stack.pop()
                first = stack.pop()
                if isinstance(first, tuple):
                    stack.append(first + (second,))
                else:
                    stack.append((first, second))

    return stack.pop()

def sqrt(a):
    return a ** 0.5

def pow(a):
    num, p = a
    return num ** p

print(calc('pow(2, 8)', {'sqrt': sqrt, 'pow':pow}))