# Tarea 1 — Analizador Sintáctico y AST

Parser descendente recursivo que lee una gramática desde un archivo `.txt`, tokeniza una expresión matemática y construye un Árbol de Sintaxis Abstracta (AST) sin dependencias externas.

## Uso

```bash
python Tarea1.py entrada.txt
```

El archivo de entrada se divide con `---`. Arriba va la gramática (documentativa), abajo la expresión a analizar:

```
expresion : termino ((SUMA | RESTA) termino)*
termino   : factor ((MUL | DIV) factor)*
factor    : NUM | LPAREN expresion RPAREN
---
2 + 3 * (4 - 1)
```

## Salida esperada

```
🔑 Tokens generados:
   NUM        → '2'
   SUMA       → '+'
   ...

🌳 Árbol de Sintaxis Abstracta (AST):

└── BinOp(+)
    ├── Num(2)
    └── BinOp(*)
        ├── Num(3)
        └── BinOp(-)
            ├── Num(4)
            └── Num(1)

📐 Representación infija: (Num(2) + (Num(3) * (Num(4) - Num(1))))
✅ Resultado: 11.0
```

## Cómo funciona

La gramática implementada respeta la jerarquía matemática estándar:

```
expresion → termino   (('+' | '-') termino)*
termino   → factor    (('*' | '/') factor)*
factor    → NUM | '(' expresion ')'
```

Al poner `*` en un nivel más profundo que `+`, la multiplicación se evalúa primero de forma natural, sin necesidad de reglas de precedencia explícitas.

El parser es LL(1) — mira un token adelante para decidir qué producción aplicar. No hay backtracking.

## Tests

```bash
python -m pytest test_tarea1.py -v
```

`test_tarea1.py`:

```python
import subprocess, textwrap, tempfile, os

def run(expr):
    contenido = textwrap.dedent(f"""\
        expresion : termino ((SUMA | RESTA) termino)*
        termino   : factor ((MUL | DIV) factor)*
        factor    : NUM | LPAREN expresion RPAREN
        ---
        {expr}
    """)
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        f.write(contenido)
        ruta = f.name
    result = subprocess.run(["python", "Tarea1.py", ruta], capture_output=True, text=True)
    os.unlink(ruta)
    return result.stdout

def extraer_resultado(salida):
    for linea in salida.splitlines():
        if "Resultado" in linea:
            return float(linea.split(":")[-1].strip())
    raise ValueError("No se encontró resultado")

def test_suma_simple():
    assert extraer_resultado(run("3 + 4")) == 7.0

def test_precedencia_mul_sobre_suma():
    assert extraer_resultado(run("2 + 3 * 4")) == 14.0

def test_parentesis():
    assert extraer_resultado(run("(2 + 3) * 4")) == 20.0

def test_expresion_compleja():
    assert extraer_resultado(run("2 + 3 * (4 - 1)")) == 11.0

def test_division():
    assert extraer_resultado(run("10 / 2 + 1")) == 6.0

def test_resta_encadenada():
    # asociatividad izquierda: (10 - 3) - 2 = 5
    assert extraer_resultado(run("10 - 3 - 2")) == 5.0
```

## Requisitos

Python 3.10+. Sin dependencias externas.
