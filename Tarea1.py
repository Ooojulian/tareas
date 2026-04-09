"""
Tarea 1: Analizador Sintáctico y Árbol de Sintaxis Abstracta (AST)
==================================================================
Uso: python Tarea1.py entrada.txt

Formato del archivo de entrada (entrada.txt):
----------------------------------------------
expresion : termino ((SUMA | RESTA) termino)*
termino   : factor ((MUL | DIV) factor)*
factor    : NUM | LPAREN expresion RPAREN
---
2 + 3 * (4 - 1)

La línea "---" separa la gramática de la cadena a evaluar.
"""

import sys
import re

# ─────────────────────────────────────────────────────────────────────────────
# 1. Lectura del archivo de entrada
# ─────────────────────────────────────────────────────────────────────────────

def leer_entrada(ruta: str) -> tuple[str, str]:
    """Lee el archivo y devuelve (sección_gramática, cadena_a_evaluar)."""
    with open(ruta, "r", encoding="utf-8") as f:
        contenido = f.read()

    partes = contenido.split("---")
    if len(partes) < 2:
        print("ERROR: El archivo debe contener '---' separando gramática y cadena.")
        sys.exit(1)

    seccion_gramatica = partes[0].strip()
    cadena_entrada    = partes[1].strip()
    return seccion_gramatica, cadena_entrada


# ─────────────────────────────────────────────────────────────────────────────
# 2. Tokenizador manual (lexer)
# ─────────────────────────────────────────────────────────────────────────────

TOKEN_PATRON = re.compile(
    r"\s*(?:"
    r"(?P<NUM>\d+(\.\d+)?)"       # número entero o decimal
    r"|(?P<SUMA>\+)"
    r"|(?P<RESTA>-)"
    r"|(?P<MUL>\*)"
    r"|(?P<DIV>/)"
    r"|(?P<LPAREN>\()"
    r"|(?P<RPAREN>\))"
    r")\s*"
)

def tokenizar(cadena: str) -> list[tuple[str, str]]:
    """Convierte la cadena en una lista de (tipo_token, valor)."""
    tokens = []
    pos = 0
    while pos < len(cadena):
        m = TOKEN_PATRON.match(cadena, pos)
        if not m:
            print(f"ERROR léxico: carácter inesperado en posición {pos}: '{cadena[pos]}'")
            sys.exit(1)
        tipo = m.lastgroup
        if tipo != "None":
            tokens.append((tipo, m.group()))
        pos = m.end()
    tokens.append(("EOF", ""))
    return tokens


# ─────────────────────────────────────────────────────────────────────────────
# 3. Nodos del AST
# ─────────────────────────────────────────────────────────────────────────────

class NodoNum:
    def __init__(self, valor):
        self.valor = valor

    def __repr__(self):
        return f"Num({self.valor})"

class NodoBinario:
    def __init__(self, operador, izq, der):
        self.operador = operador
        self.izq = izq
        self.der = der

    def __repr__(self):
        return f"({self.izq} {self.operador} {self.der})"


# ─────────────────────────────────────────────────────────────────────────────
# 4. Parser descendente recursivo (LL)
# ─────────────────────────────────────────────────────────────────────────────
#
# Gramática implementada (jerarquía estándar):
#   expresion → termino (('+' | '-') termino)*
#   termino   → factor  (('*' | '/') factor)*
#   factor    → NUM | '(' expresion ')'

class Parser:
    def __init__(self, tokens: list[tuple[str, str]]):
        self.tokens = tokens
        self.pos    = 0

    def token_actual(self):
        return self.tokens[self.pos]

    def consumir(self, tipo_esperado: str):
        tipo, valor = self.token_actual()
        if tipo != tipo_esperado:
            print(f"ERROR sintáctico: se esperaba '{tipo_esperado}' pero se encontró '{tipo}' ('{valor}')")
            sys.exit(1)
        self.pos += 1
        return valor

    # expresion → termino (('+' | '-') termino)*
    def expresion(self):
        nodo = self.termino()
        while self.token_actual()[0] in ("SUMA", "RESTA"):
            op = self.consumir(self.token_actual()[0])
            der = self.termino()
            nodo = NodoBinario(op.strip(), nodo, der)
        return nodo

    # termino → factor (('*' | '/') factor)*
    def termino(self):
        nodo = self.factor()
        while self.token_actual()[0] in ("MUL", "DIV"):
            op = self.consumir(self.token_actual()[0])
            der = self.factor()
            nodo = NodoBinario(op.strip(), nodo, der)
        return nodo

    # factor → NUM | '(' expresion ')'
    def factor(self):
        tipo, valor = self.token_actual()
        if tipo == "NUM":
            self.consumir("NUM")
            return NodoNum(valor.strip())
        elif tipo == "LPAREN":
            self.consumir("LPAREN")
            nodo = self.expresion()
            self.consumir("RPAREN")
            return nodo
        else:
            print(f"ERROR sintáctico: token inesperado '{tipo}' ('{valor}')")
            sys.exit(1)

    def parsear(self):
        arbol = self.expresion()
        if self.token_actual()[0] != "EOF":
            print(f"ERROR: tokens extra al final: {self.tokens[self.pos:]}")
            sys.exit(1)
        return arbol


# ─────────────────────────────────────────────────────────────────────────────
# 5. Visualización del AST en consola
# ─────────────────────────────────────────────────────────────────────────────

def imprimir_ast(nodo, prefijo: str = "", es_ultimo: bool = True):
    """
    Imprime el AST con líneas tipo árbol de directorio.
    Ejemplo de salida:
        BinOp(+)
        ├── Num(2)
        └── BinOp(*)
            ├── Num(3)
            └── Num(4)
    """
    conector = "└── " if es_ultimo else "├── "
    extension = "    " if es_ultimo else "│   "

    if isinstance(nodo, NodoNum):
        print(prefijo + conector + f"Num({nodo.valor})")

    elif isinstance(nodo, NodoBinario):
        print(prefijo + conector + f"BinOp({nodo.operador})")
        nuevo_prefijo = prefijo + extension
        imprimir_ast(nodo.izq, nuevo_prefijo, es_ultimo=False)
        imprimir_ast(nodo.der, nuevo_prefijo, es_ultimo=True)


def evaluar_ast(nodo) -> float:
    """Evalúa el AST y devuelve el resultado numérico."""
    if isinstance(nodo, NodoNum):
        return float(nodo.valor)
    elif isinstance(nodo, NodoBinario):
        izq = evaluar_ast(nodo.izq)
        der = evaluar_ast(nodo.der)
        if nodo.operador == "+":  return izq + der
        if nodo.operador == "-":  return izq - der
        if nodo.operador == "*":  return izq * der
        if nodo.operador == "/":
            if der == 0:
                print("ERROR: División por cero.")
                sys.exit(1)
            return izq / der


# ─────────────────────────────────────────────────────────────────────────────
# 6. Punto de entrada principal
# ─────────────────────────────────────────────────────────────────────────────

def main():
    if len(sys.argv) < 2:
        print("Uso: python Tarea1.py entrada.txt")
        sys.exit(1)

    ruta = sys.argv[1]
    seccion_gramatica, cadena = leer_entrada(ruta)

    print("=" * 60)
    print("  TAREA 1 — Analizador Sintáctico y AST")
    print("=" * 60)
    print(f"\n📄 Gramática leída:")
    for linea in seccion_gramatica.splitlines():
        print(f"   {linea}")

    print(f"\n🔤 Cadena a analizar: {cadena}\n")

    # Tokenización
    tokens = tokenizar(cadena)
    print(f"🔑 Tokens generados:")
    for t in tokens:
        if t[0] != "EOF":
            print(f"   {t[0]:10s} → '{t[1]}'")

    # Parsing y construcción del AST
    parser = Parser(tokens)
    arbol  = parser.parsear()

    # Mostrar AST
    print(f"\n🌳 Árbol de Sintaxis Abstracta (AST):")
    print()
    imprimir_ast(arbol, prefijo="", es_ultimo=True)

    # Representación infix del AST
    print(f"\n📐 Representación infija (agrupación): {arbol}")

    # Evaluación
    resultado = evaluar_ast(arbol)
    print(f"\n✅ Resultado de la evaluación: {resultado}")
    print("=" * 60)


if __name__ == "__main__":
    main()
