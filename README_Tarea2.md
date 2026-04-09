# Tarea 2 — CYK vs. Parser Lineal

Comparación empírica de complejidad entre el algoritmo **CYK** (O(n³)) y un **parser descendente recursivo** (O(n)) sobre la misma gramática aritmética.

## Uso

```bash
python Tarea2.py
```

El script corre solo: genera cadenas de prueba, mide tiempos y guarda la gráfica en `comparacion_algoritmos.png`.

## Resultados obtenidos

| Tokens (n) | CYK (ms) | Lineal (ms) | Factor |
|---|---|---|---|
| 3 | 0.005 | 0.001 | ~5× |
| 39 | 2.1 | 0.01 | ~200× |
| 99 | 32.0 | 0.03 | ~1000× |
| 199 | 268.3 | 0.06 | ~4000× |
| 399 | 2371.8 | 0.13 | ~17000× |

Con n=200 operandos el CYK tarda más de **2 segundos** mientras el parser lineal responde en **0.13 ms**.

## Gramática

La gramática original:

```
E → E + T | T
T → T * F | F
F → num
```

Convertida a **Forma Normal de Chomsky (CNF)** para CYK:

```
E      → E PlusT   |  T
PlusT  → plus T
T      → T TimesF  |  F
TimesF → times F
F      → num
```

CNF exige que cada producción sea `A → B C` (dos no-terminales) o `A → a` (un terminal). Ninguna producción puede tener mezcla ni cadena vacía.

## Por qué CYK es O(n³)

El algoritmo llena una tabla triangular de tamaño n×n. Para cada celda (i, j) prueba todos los puntos de corte k entre i y j — lo que da tres bucles anidados. En la práctica esto se vuelve prohibitivo rápido: doblar la longitud de la cadena multiplica el tiempo por 8.

El parser lineal recorre los tokens una sola vez, sin retroceder ni repetir trabajo.

## Tests

```bash
python -m pytest test_tarea2.py -v
```

`test_tarea2.py`:

```python
from Tarea2 import cyk, parsear_lineal, generar_cadena

# ── correctitud ────────────────────────────────────────────────────────────

def test_cadena_minima():
    assert cyk(["num"]) == True
    assert parsear_lineal(["num"]) == True

def test_suma():
    tokens = ["num", "+", "num"]
    assert cyk(tokens) == True
    assert parsear_lineal(tokens) == True

def test_mul():
    tokens = ["num", "*", "num"]
    assert cyk(tokens) == True
    assert parsear_lineal(tokens) == True

def test_cadena_invalida_doble_op():
    tokens = ["num", "+", "+"]
    assert cyk(tokens) == False
    assert parsear_lineal(tokens) == False

def test_cadena_invalida_solo_op():
    tokens = ["+"]
    assert cyk(tokens) == False
    assert parsear_lineal(tokens) == False

def test_cadena_larga():
    tokens = generar_cadena(20)
    assert cyk(tokens) == True
    assert parsear_lineal(tokens) == True

# ── ambos parsers deben coincidir siempre ─────────────────────────────────

def test_consistencia():
    import random
    random.seed(42)
    for _ in range(50):
        n = random.randint(1, 15)
        tokens = generar_cadena(n)
        assert cyk(tokens) == parsear_lineal(tokens)
```

## Requisitos

```
matplotlib
```

```bash
pip install matplotlib
```

Python 3.10+.
