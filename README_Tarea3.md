# Tarea 3 — Asociatividad y Precedencia

Cuatro parsers que analizan la **misma cadena** con reglas de gramática distintas, produciendo árboles AST y resultados diferentes. Demuestra que la estructura de una gramática no es cosmética — define semántica.

## Uso

```bash
python Tarea3.py
```

## Los cuatro casos

### 1. Asociatividad por la izquierda

Regla: `expr → expr "-" num`

```
Cadena: 10 - 5 - 2

└── BinOp('-')
    ├── BinOp('-')
    │   ├── Num(10)
    │   └── Num(5)
    └── Num(2)

Agrupación: (10 - 5) - 2 = 3
```

### 2. Asociatividad por la derecha

Regla: `expr → num "-" expr`

```
Cadena: 10 - 5 - 2

└── BinOp('-')
    ├── Num(10)
    └── BinOp('-')
        ├── Num(5)
        └── Num(2)

Agrupación: 10 - (5 - 2) = 7
```

### 3. Precedencia correcta (`*` antes que `+`)

```
expr   → term   ('+' term)*
term   → factor ('*' factor)*
factor → NUM
```

```
Cadena: 2 + 3 * 4

└── BinOp('+')
    ├── Num(2)
    └── BinOp('*')
        ├── Num(3)
        └── Num(4)

Agrupación: 2 + (3 * 4) = 14
```

### 4. Precedencia invertida (`+` antes que `*`)

```
mult_expr → sum_expr ('*' sum_expr)*
sum_expr  → factor   ('+' factor)*
factor    → NUM
```

```
Cadena: 2 + 3 * 4

└── BinOp('*')
    ├── BinOp('+')
    │   ├── Num(2)
    │   └── Num(3)
    └── Num(4)

Agrupación: (2 + 3) * 4 = 20
```

## La idea central

En un parser descendente recursivo, **el operador que aparece más adentro en la jerarquía de funciones tiene más precedencia**. Si `term()` llama a `factor()` y `expr()` llama a `term()`, entonces `*` (manejado en `term`) se agrupa antes que `+` (manejado en `expr`).

Lo mismo con asociatividad: un bucle `while` acumula hacia la izquierda; una llamada recursiva al mismo símbolo acumula hacia la derecha.

## Tabla resumen

| Caso | Entrada | Agrupación | Resultado |
|---|---|---|---|
| Asoc. izquierda | `10 - 5 - 2` | `(10 - 5) - 2` | **3** |
| Asoc. derecha | `10 - 5 - 2` | `10 - (5 - 2)` | **7** |
| Prec. correcta | `2 + 3 * 4` | `2 + (3 * 4)` | **14** |
| Prec. invertida | `2 + 3 * 4` | `(2 + 3) * 4` | **20** |

## Tests

```bash
python -m pytest test_tarea3.py -v
```

`test_tarea3.py`:

```python
from Tarea3 import (
    parsear_asoc_izquierda,
    parsear_asoc_derecha,
    parsear_precedencia_correcta,
    parsear_precedencia_invertida,
    evaluar,
)

# ── asociatividad ──────────────────────────────────────────────────────────

def test_asoc_izquierda_resultado():
    assert evaluar(parsear_asoc_izquierda("10 - 5 - 2")) == 3.0

def test_asoc_derecha_resultado():
    assert evaluar(parsear_asoc_derecha("10 - 5 - 2")) == 7.0

def test_asoc_izquierda_agrupacion():
    arbol = parsear_asoc_izquierda("10 - 5 - 2")
    # raíz debe tener como hijo izquierdo otro BinOp (agrupación izquierda)
    from Tarea3 import BinOp
    assert isinstance(arbol, BinOp)
    assert isinstance(arbol.izq, BinOp)   # (10-5) está a la izquierda

def test_asoc_derecha_agrupacion():
    arbol = parsear_asoc_derecha("10 - 5 - 2")
    from Tarea3 import BinOp
    assert isinstance(arbol, BinOp)
    assert isinstance(arbol.der, BinOp)   # (5-2) está a la derecha

# ── precedencia ────────────────────────────────────────────────────────────

def test_prec_correcta():
    assert evaluar(parsear_precedencia_correcta("2 + 3 * 4")) == 14.0

def test_prec_invertida():
    assert evaluar(parsear_precedencia_invertida("2 + 3 * 4")) == 20.0

def test_prec_correcta_agrupacion():
    arbol = parsear_precedencia_correcta("2 + 3 * 4")
    from Tarea3 import BinOp
    # raíz es +, hijo derecho es *
    assert arbol.op == "+"
    assert arbol.der.op == "*"

def test_prec_invertida_agrupacion():
    arbol = parsear_precedencia_invertida("2 + 3 * 4")
    from Tarea3 import BinOp
    # raíz es *, hijo izquierdo es +
    assert arbol.op == "*"
    assert arbol.izq.op == "+"

# ── misma cadena, distinto resultado ──────────────────────────────────────

def test_misma_cadena_distintos_resultados():
    r1 = evaluar(parsear_asoc_izquierda("10 - 5 - 2"))
    r2 = evaluar(parsear_asoc_derecha("10 - 5 - 2"))
    assert r1 != r2

def test_misma_cadena_distintos_resultados_prec():
    r1 = evaluar(parsear_precedencia_correcta("2 + 3 * 4"))
    r2 = evaluar(parsear_precedencia_invertida("2 + 3 * 4"))
    assert r1 != r2
```

## Requisitos

Python 3.10+. Sin dependencias externas.
