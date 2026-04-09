"""
Tarea 3: Análisis de Asociatividad y Precedencia
=================================================
Uso: python Tarea3.py

Implementa cuatro versiones de gramáticas aritméticas para demostrar
cómo la estructura de las reglas altera el resultado de una operación:

  1. Asociatividad por la izquierda  →  expr: expr "-" num
  2. Asociatividad por la derecha   →  expr: num "-" expr
  3. Precedencia matemática correcta →  * antes que +
  4. Precedencia invertida           →  + antes que *

Para cada versión se muestra el AST generado visualmente en consola.
"""

# ─────────────────────────────────────────────────────────────────────────────
# Nodos del AST (compartidos por todos los parsers)
# ─────────────────────────────────────────────────────────────────────────────

class Num:
    def __init__(self, valor):
        self.valor = valor
    def __repr__(self):
        return str(self.valor)

class BinOp:
    def __init__(self, op, izq, der):
        self.op  = op
        self.izq = izq
        self.der = der
    def __repr__(self):
        return f"({self.izq} {self.op} {self.der})"


# ─────────────────────────────────────────────────────────────────────────────
# Utilidades de visualización
# ─────────────────────────────────────────────────────────────────────────────

def imprimir_ast(nodo, prefijo="", es_ultimo=True):
    """Imprime el AST como árbol de directorio."""
    conector  = "└── " if es_ultimo else "├── "
    extension = "    " if es_ultimo else "│   "

    if isinstance(nodo, Num):
        print(prefijo + conector + f"Num({nodo.valor})")
    elif isinstance(nodo, BinOp):
        print(prefijo + conector + f"BinOp('{nodo.op}')")
        nuevo = prefijo + extension
        imprimir_ast(nodo.izq, nuevo, es_ultimo=False)
        imprimir_ast(nodo.der, nuevo, es_ultimo=True)


def evaluar(nodo) -> float:
    if isinstance(nodo, Num):
        return float(nodo.valor)
    if nodo.op == "+": return evaluar(nodo.izq) + evaluar(nodo.der)
    if nodo.op == "-": return evaluar(nodo.izq) - evaluar(nodo.der)
    if nodo.op == "*": return evaluar(nodo.izq) * evaluar(nodo.der)
    if nodo.op == "/": return evaluar(nodo.izq) / evaluar(nodo.der)


def mostrar_caso(titulo: str, descripcion: str, cadena: str, arbol, resultado: float):
    ancho = 62
    print("\n" + "═" * ancho)
    print(f"  {titulo}")
    print(f"  {descripcion}")
    print("─" * ancho)
    print(f"  Cadena de entrada : {cadena}")
    print(f"  Agrupación (repr) : {arbol}")
    print(f"  Resultado         : {resultado}")
    print()
    print("  AST:")
    imprimir_ast(arbol, prefijo="    ", es_ultimo=True)
    print("═" * ancho)


# ─────────────────────────────────────────────────────────────────────────────
# Tokenizador simple
# ─────────────────────────────────────────────────────────────────────────────

import re

_PATRON = re.compile(r"\s*(\d+|\+|-|\*|/)\s*")

def tokenizar(cadena: str) -> list[str]:
    return _PATRON.findall(cadena) + ["$"]   # $ = EOF


# ─────────────────────────────────────────────────────────────────────────────
# ─────────────────────────────────────────────────────────────────────────────
# GRAMÁTICA 1 — Asociatividad por la IZQUIERDA
# ─────────────────────────────────────────────────────────────────────────────
#
# Regla (recursiva a la izquierda, simulada con iteración):
#   expr → expr "-" num   |  num
#
# La recursividad a la izquierda construye el árbol acumulando
# el operando izquierdo, lo que produce agrupación (a-b)-c.
#
# 10 - 5 - 2  →  (10 - 5) - 2  = 3

def parsear_asoc_izquierda(cadena: str):
    """
    expr → num ('-' num)*    (iterativo → equivalente a recursividad izquierda)
    Simula: expr : expr "-" num  (acumulación izquierda)
    """
    tokens = tokenizar(cadena)
    pos    = [0]

    def consumir():
        tok = tokens[pos[0]]
        pos[0] += 1
        return tok

    def actual():
        return tokens[pos[0]]

    # Lee el primer número
    nodo = Num(int(consumir()))

    # Acumula por la izquierda: ((...((a op b) op c) op d)...)
    while actual() == "-":
        consumir()                      # consume '-'
        der = Num(int(consumir()))
        nodo = BinOp("-", nodo, der)    # izq acumula

    return nodo


# ─────────────────────────────────────────────────────────────────────────────
# GRAMÁTICA 2 — Asociatividad por la DERECHA
# ─────────────────────────────────────────────────────────────────────────────
#
# Regla (recursiva a la derecha):
#   expr → num "-" expr   |  num
#
# 10 - 5 - 2  →  10 - (5 - 2)  = 7

def parsear_asoc_derecha(cadena: str):
    """
    expr → num ('-' expr)?    (recursivo a la derecha)
    Simula: expr : num "-" expr
    """
    tokens = tokenizar(cadena)
    pos    = [0]

    def consumir():
        tok = tokens[pos[0]]
        pos[0] += 1
        return tok

    def actual():
        return tokens[pos[0]]

    def expr():
        # Lee un número
        izq = Num(int(consumir()))
        # Si sigue un '-', el resto es otro expr (recursión derecha)
        if actual() == "-":
            consumir()          # consume '-'
            der = expr()        # recursión → agrupa a la derecha
            return BinOp("-", izq, der)
        return izq

    return expr()


# ─────────────────────────────────────────────────────────────────────────────
# GRAMÁTICA 3 — Precedencia MATEMÁTICA CORRECTA (* antes que +)
# ─────────────────────────────────────────────────────────────────────────────
#
# expr   → term   ('+' term)*       (nivel de +, menor precedencia)
# term   → factor ('*' factor)*     (nivel de *, mayor precedencia)
# factor → NUM
#
# 2 + 3 * 4  →  2 + (3 * 4) = 14

def parsear_precedencia_correcta(cadena: str):
    tokens = tokenizar(cadena)
    pos    = [0]

    def consumir():
        tok = tokens[pos[0]]
        pos[0] += 1
        return tok

    def actual():
        return tokens[pos[0]]

    def factor():
        return Num(int(consumir()))

    def term():
        nodo = factor()
        while actual() == "*":
            consumir()
            nodo = BinOp("*", nodo, factor())
        return nodo

    def expr():
        nodo = term()
        while actual() == "+":
            consumir()
            nodo = BinOp("+", nodo, term())
        return nodo

    return expr()


# ─────────────────────────────────────────────────────────────────────────────
# GRAMÁTICA 4 — Precedencia INVERTIDA (+ antes que *)
# ─────────────────────────────────────────────────────────────────────────────
#
# Aquí la suma está en el nivel más profundo (mayor precedencia)
# y la multiplicación en el nivel externo (menor precedencia).
#
# mult_expr → sum_expr ('*' sum_expr)*    (nivel externo: *)
# sum_expr  → factor   ('+' factor)*     (nivel interno: +)
# factor    → NUM
#
# 2 + 3 * 4  →  (2 + 3) * 4 = 20

def parsear_precedencia_invertida(cadena: str):
    tokens = tokenizar(cadena)
    pos    = [0]

    def consumir():
        tok = tokens[pos[0]]
        pos[0] += 1
        return tok

    def actual():
        return tokens[pos[0]]

    def factor():
        return Num(int(consumir()))

    def sum_expr():
        # '+' tiene MÁS precedencia → está más adentro en la gramática
        nodo = factor()
        while actual() == "+":
            consumir()
            nodo = BinOp("+", nodo, factor())
        return nodo

    def mult_expr():
        # '*' tiene MENOS precedencia → está más afuera
        nodo = sum_expr()
        while actual() == "*":
            consumir()
            nodo = BinOp("*", nodo, sum_expr())
        return nodo

    return mult_expr()


# ─────────────────────────────────────────────────────────────────────────────
# Punto de entrada — ejecutar los cuatro casos
# ─────────────────────────────────────────────────────────────────────────────

def main():
    print()
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║     TAREA 3 — Análisis de Asociatividad y Precedencia       ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print()
    print("  Demostración de cómo la estructura de la gramática altera")
    print("  el resultado de una misma expresión de entrada.")

    # ── Caso 1: Asociatividad por la izquierda ────────────────────────────────
    cadena1 = "10 - 5 - 2"
    arbol1  = parsear_asoc_izquierda(cadena1)
    mostrar_caso(
        titulo      = "CASO 1 — Asociatividad por la IZQUIERDA",
        descripcion = "Regla: expr → expr '-' num   ⟹   agrupa (a-b)-c",
        cadena      = cadena1,
        arbol       = arbol1,
        resultado   = evaluar(arbol1)
    )

    # ── Caso 2: Asociatividad por la derecha ──────────────────────────────────
    cadena2 = "10 - 5 - 2"
    arbol2  = parsear_asoc_derecha(cadena2)
    mostrar_caso(
        titulo      = "CASO 2 — Asociatividad por la DERECHA",
        descripcion = "Regla: expr → num '-' expr   ⟹   agrupa a-(b-c)",
        cadena      = cadena2,
        arbol       = arbol2,
        resultado   = evaluar(arbol2)
    )

    # ── Caso 3: Precedencia correcta (* > +) ─────────────────────────────────
    cadena3 = "2 + 3 * 4"
    arbol3  = parsear_precedencia_correcta(cadena3)
    mostrar_caso(
        titulo      = "CASO 3 — Precedencia MATEMÁTICA CORRECTA  (* > +)",
        descripcion = "expr→term('+' term)*, term→factor('*' factor)*",
        cadena      = cadena3,
        arbol       = arbol3,
        resultado   = evaluar(arbol3)
    )

    # ── Caso 4: Precedencia invertida (+ > *) ────────────────────────────────
    cadena4 = "2 + 3 * 4"
    arbol4  = parsear_precedencia_invertida(cadena4)
    mostrar_caso(
        titulo      = "CASO 4 — Precedencia INVERTIDA  (+ > *)",
        descripcion = "mult_expr→sum_expr('*' sum_expr)*, sum_expr→factor('+' factor)*",
        cadena      = cadena4,
        arbol       = arbol4,
        resultado   = evaluar(arbol4)
    )

    # ── Tabla resumen ─────────────────────────────────────────────────────────
    print()
    print("┌─────────────────────────────────────────────────────────────┐")
    print("│                     TABLA RESUMEN                          │")
    print("├───────────┬──────────────────────────┬──────────┬──────────┤")
    print("│   Caso    │      Agrupación           │ Entrada  │Resultado │")
    print("├───────────┼──────────────────────────┼──────────┼──────────┤")
    print(f"│ Asoc. Izq │ {arbol1!r:25s}│ {cadena1:8s} │ {evaluar(arbol1):8.1f} │")
    print(f"│ Asoc. Der │ {arbol2!r:25s}│ {cadena2:8s} │ {evaluar(arbol2):8.1f} │")
    print(f"│ Prec. OK  │ {arbol3!r:25s}│ {cadena3:8s} │ {evaluar(arbol3):8.1f} │")
    print(f"│ Prec. Inv │ {arbol4!r:25s}│ {cadena4:8s} │ {evaluar(arbol4):8.1f} │")
    print("└───────────┴──────────────────────────┴──────────┴──────────┘")
    print()
    print("  Conclusión: La MISMA cadena produce DISTINTOS resultados")
    print("  dependiendo de cómo estén escritas las reglas de la gramática.")
    print()


if __name__ == "__main__":
    main()
