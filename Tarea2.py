"""
Tarea 2: Comparación de Algoritmos — CYK (O(n³)) vs. Lineal (O(n))
====================================================================
Uso: python Tarea2.py

Este script:
  1. Implementa el algoritmo CYK sobre una gramática en Forma Normal de Chomsky (CNF).
  2. Implementa un parser LALR/lineal manual para la misma gramática.
  3. Mide el tiempo de ambos con cadenas de distintas longitudes.
  4. Genera una gráfica comparativa con matplotlib.

Gramática aritmética en CNF utilizada
──────────────────────────────────────
La gramática original:
    E → E + T | T
    T → T * F | F
    F → ( E ) | num

Se convierte a CNF (solo producciones A→BC o A→a):

    E  → E A1 | T
    A1 → PT T         (representa "+ T"; introducimos A1 = + T)
    T  → T A2 | F
    A2 → MT F         (representa "* F")
    F  → num

Para el CYK puro usamos la versión simplificada sobre cadenas de tokens
binarios (solo dígitos y operadores), sin paréntesis, para mantener
la gramática exactamente en CNF. La cadena de prueba es:
    num + num * num + num * num ...  (longitud n = número de tokens)

CNF utilizada en CYK:
    E  → E PlusT          PlusT → plus T
    E  → T
    T  → T TimesF         TimesF → times F
    T  → F
    F  → num
"""

import time
import random
import matplotlib
matplotlib.use("Agg")          # backend sin GUI para guardar a archivo
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker


# ─────────────────────────────────────────────────────────────────────────────
# 1. Gramática en CNF — definición de producciones
# ─────────────────────────────────────────────────────────────────────────────

# Terminales (tokens posibles)
TERMINAL_NUM  = "num"
TERMINAL_PLUS = "+"
TERMINAL_TIMES = "*"

# Producciones CNF representadas como:
#   No-terminal → [No-terminal, No-terminal]   (regla binaria)
#   No-terminal → terminal                      (regla unitaria a terminal)
#
# Usamos strings como símbolos.

PRODUCCIONES_BINARIAS = {
    # E  → E  PlusT
    ("E", "PlusT"): "E",
    # E  → T
    ("E",): None,               # se maneja como unitaria más abajo
    # PlusT → plus T   (no binaria en sí misma; la modelamos de otra forma)
    # T  → T  TimesF
    ("T", "TimesF"): "T",
    # TimesF → times F
    ("times", "F"): "TimesF",
    # PlusT  → plus T
    ("plus", "T"): "PlusT",
}

# Para CYK necesitamos una estructura de consulta inversa:
#   dado par de no-terminales (B, C), ¿qué no-terminal A → B C existe?
REGLAS_BINARIAS: list[tuple[str, str, str]] = [
    # (A,  B,       C      )
    ("E",      "E",      "PlusT" ),
    ("T",      "T",      "TimesF"),
    ("TimesF", "times",  "F"     ),
    ("PlusT",  "plus",   "T"     ),
]

# Reglas unitarias: A → B (no-terminal a no-terminal)
REGLAS_UNITARIAS: list[tuple[str, str]] = [
    ("E", "T"),
    ("T", "F"),
]

# Reglas terminales: A → terminal
REGLAS_TERMINALES: dict[str, str] = {
    TERMINAL_NUM:   "F",
    TERMINAL_PLUS:  "plus",
    TERMINAL_TIMES: "times",
}

SIMBOLO_INICIO = "E"


# ─────────────────────────────────────────────────────────────────────────────
# 2. Generador de cadenas de prueba
# ─────────────────────────────────────────────────────────────────────────────

def generar_cadena(n_nums: int) -> list[str]:
    """
    Genera una cadena de la forma: num (+|*) num (+|*) num …
    con n_nums números, resultando en 2*n_nums - 1 tokens.
    """
    if n_nums < 1:
        return [TERMINAL_NUM]
    tokens = [TERMINAL_NUM]
    for _ in range(n_nums - 1):
        op = random.choice([TERMINAL_PLUS, TERMINAL_TIMES])
        tokens += [op, TERMINAL_NUM]
    return tokens


# ─────────────────────────────────────────────────────────────────────────────
# 3. Algoritmo CYK — O(n³)
# ─────────────────────────────────────────────────────────────────────────────

def cyk(tokens: list[str]) -> bool:
    """
    Implementación del algoritmo Cocke-Younger-Kasami.
    Retorna True si la cadena pertenece al lenguaje, False si no.

    tabla[i][j] = conjunto de no-terminales que derivan tokens[i..j]
    """
    n = len(tokens)
    if n == 0:
        return False

    # Inicializar tabla como lista de listas de conjuntos
    tabla: list[list[set]] = [[set() for _ in range(n)] for _ in range(n)]

    # Paso 1: llenar diagonal con reglas terminales y unitarias
    for i, tok in enumerate(tokens):
        nt = REGLAS_TERMINALES.get(tok)
        if nt:
            tabla[i][i].add(nt)
        # Cerrar bajo reglas unitarias
        cambio = True
        while cambio:
            cambio = False
            for (a, b) in REGLAS_UNITARIAS:
                if b in tabla[i][i] and a not in tabla[i][i]:
                    tabla[i][i].add(a)
                    cambio = True

    # Paso 2: llenar el resto de la tabla (longitudes crecientes)
    for largo in range(2, n + 1):          # largo de la subcadena
        for i in range(n - largo + 1):     # inicio
            j = i + largo - 1              # fin
            for k in range(i, j):          # punto de partición
                for (a, b, c) in REGLAS_BINARIAS:
                    if b in tabla[i][k] and c in tabla[k+1][j]:
                        tabla[i][j].add(a)
            # Cerrar bajo reglas unitarias
            cambio = True
            while cambio:
                cambio = False
                for (a, b) in REGLAS_UNITARIAS:
                    if b in tabla[i][j] and a not in tabla[i][j]:
                        tabla[i][j].add(a)
                        cambio = True

    return SIMBOLO_INICIO in tabla[0][n - 1]


# ─────────────────────────────────────────────────────────────────────────────
# 4. Parser lineal O(n) — Descenso recursivo
# ─────────────────────────────────────────────────────────────────────────────
#
# Para la misma gramática (sin paréntesis en las cadenas de prueba):
#   E → T ('+' T | '*' T)*     ← simplificación sin paréntesis
#
# El parser solo necesita una pasada lineal sobre los tokens.

class ParserLineal:
    def __init__(self, tokens: list[str]):
        self.tokens = tokens
        self.pos    = 0

    def actual(self) -> str:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return "EOF"

    def consumir(self):
        tok = self.actual()
        self.pos += 1
        return tok

    def parsear(self) -> bool:
        try:
            self._E()
            return self.actual() == "EOF"
        except ValueError:
            return False

    def _E(self):
        self._T()
        while self.actual() == TERMINAL_PLUS:
            self.consumir()
            self._T()

    def _T(self):
        self._F()
        while self.actual() == TERMINAL_TIMES:
            self.consumir()
            self._F()

    def _F(self):
        if self.actual() == TERMINAL_NUM:
            self.consumir()
        else:
            raise ValueError(f"Se esperaba num, se obtuvo: {self.actual()}")


def parsear_lineal(tokens: list[str]) -> bool:
    return ParserLineal(tokens).parsear()


# ─────────────────────────────────────────────────────────────────────────────
# 5. Medición de rendimiento
# ─────────────────────────────────────────────────────────────────────────────

def medir_tiempos(
    tamanios: list[int],
    repeticiones: int = 5
) -> tuple[list[float], list[float]]:
    """
    Para cada tamaño n (cantidad de números en la cadena), genera varias
    cadenas y promedia el tiempo de CYK y del parser lineal.
    Devuelve (tiempos_cyk, tiempos_lineal).
    """
    tiempos_cyk    = []
    tiempos_lineal = []

    for n in tamanios:
        t_cyk_total    = 0.0
        t_lineal_total = 0.0

        for _ in range(repeticiones):
            cadena = generar_cadena(n)

            # CYK
            t0 = time.perf_counter()
            cyk(cadena)
            t_cyk_total += time.perf_counter() - t0

            # Lineal
            t0 = time.perf_counter()
            parsear_lineal(cadena)
            t_lineal_total += time.perf_counter() - t0

        tiempos_cyk.append(t_cyk_total / repeticiones)
        tiempos_lineal.append(t_lineal_total / repeticiones)

        longitud = 2 * n - 1
        print(f"  n={n:4d} (tokens={longitud:5d}) | "
              f"CYK: {tiempos_cyk[-1]*1000:10.4f} ms | "
              f"Lineal: {tiempos_lineal[-1]*1000:10.6f} ms")

    return tiempos_cyk, tiempos_lineal


# ─────────────────────────────────────────────────────────────────────────────
# 6. Generación de gráfica con matplotlib
# ─────────────────────────────────────────────────────────────────────────────

def generar_grafica(
    tamanios:      list[int],
    tiempos_cyk:   list[float],
    tiempos_lineal: list[float],
    ruta_salida:   str = "comparacion_algoritmos.png"
):
    longitudes = [2 * n - 1 for n in tamanios]   # número real de tokens

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    fig.suptitle(
        "Comparación de Rendimiento: CYK  O(n³)  vs  Parser Lineal  O(n)",
        fontsize=14, fontweight="bold", y=1.02
    )

    colores = {
        "cyk":    "#e74c3c",
        "lineal": "#2ecc71",
    }

    # ── Gráfico izquierdo: escala lineal ──────────────────────────────────────
    ax = axes[0]
    ax.plot(longitudes, [t * 1000 for t in tiempos_cyk],
            color=colores["cyk"], marker="o", linewidth=2.5,
            markersize=5, label="CYK  O(n³)")
    ax.plot(longitudes, [t * 1000 for t in tiempos_lineal],
            color=colores["lineal"], marker="s", linewidth=2.5,
            markersize=5, label="Parser Lineal  O(n)")
    ax.set_title("Escala lineal", fontsize=11)
    ax.set_xlabel("Longitud de la cadena (tokens)", fontsize=10)
    ax.set_ylabel("Tiempo promedio (ms)", fontsize=10)
    ax.legend(fontsize=9)
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.3f"))

    # ── Gráfico derecho: escala logarítmica ───────────────────────────────────
    ax2 = axes[1]
    ax2.semilogy(longitudes, [max(t * 1000, 1e-9) for t in tiempos_cyk],
                 color=colores["cyk"], marker="o", linewidth=2.5,
                 markersize=5, label="CYK  O(n³)")
    ax2.semilogy(longitudes, [max(t * 1000, 1e-9) for t in tiempos_lineal],
                 color=colores["lineal"], marker="s", linewidth=2.5,
                 markersize=5, label="Parser Lineal  O(n)")
    ax2.set_title("Escala logarítmica (eje Y)", fontsize=11)
    ax2.set_xlabel("Longitud de la cadena (tokens)", fontsize=10)
    ax2.set_ylabel("Tiempo promedio (ms) — escala log", fontsize=10)
    ax2.legend(fontsize=9)
    ax2.grid(True, linestyle="--", alpha=0.5, which="both")

    # ── Anotación explicativa ─────────────────────────────────────────────────
    nota = (
        "El crecimiento cúbico del CYK se vuelve\n"
        "dominante conforme aumenta n.\n"
        "El parser lineal permanece casi constante."
    )
    fig.text(0.5, -0.04, nota, ha="center", fontsize=9,
             style="italic", color="#555555")

    plt.tight_layout()
    plt.savefig(ruta_salida, dpi=150, bbox_inches="tight")
    print(f"\n📊 Gráfica guardada en: {ruta_salida}")


# ─────────────────────────────────────────────────────────────────────────────
# 7. Punto de entrada
# ─────────────────────────────────────────────────────────────────────────────

def main():
    print("=" * 66)
    print("  TAREA 2 — Comparación de Algoritmos: CYK vs. Parser Lineal")
    print("=" * 66)

    print("\n🔍 Verificando correctitud de ambos parsers:")
    casos = [
        (["num"],                              True,  "num"),
        (["num", "+", "num"],                  True,  "num + num"),
        (["num", "*", "num", "+", "num"],      True,  "num * num + num"),
        (["num", "+", "+"],                    False, "num + +  (inválida)"),
        (["num", "+", "num", "*", "num"],      True,  "num + num * num"),
    ]
    for tokens, esperado, desc in casos:
        r_cyk    = cyk(tokens)
        r_lineal = parsear_lineal(tokens)
        ok = "✅" if r_cyk == esperado and r_lineal == esperado else "❌"
        print(f"  {ok}  '{desc}'  →  CYK={r_cyk}  Lineal={r_lineal}  (esperado={esperado})")

    # Tamaños de prueba: número de operandos (n)
    # Los tokens totales son 2n-1
    tamanios = [2, 5, 10, 20, 35, 50, 75, 100, 130, 160, 200]

    print(f"\n⏱  Midiendo tiempos (promedio de 5 repeticiones por tamaño):\n")
    tiempos_cyk, tiempos_lineal = medir_tiempos(tamanios, repeticiones=5)

    generar_grafica(tamanios, tiempos_cyk, tiempos_lineal)

    print("\n📋 Resumen:")
    print(f"   CYK más lento (n=200):    {tiempos_cyk[-1]*1000:.4f} ms")
    print(f"   Lineal más lento (n=200): {tiempos_lineal[-1]*1000:.6f} ms")
    razon = tiempos_cyk[-1] / max(tiempos_lineal[-1], 1e-12)
    print(f"   Razón CYK/Lineal:         {razon:.1f}×  más lento")
    print("=" * 66)


if __name__ == "__main__":
    main()
