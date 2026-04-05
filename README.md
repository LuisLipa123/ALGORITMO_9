# ALGORITMO_9

Repositorio de algoritmos y estructuras de datos en Java, con una utilidad auxiliar en Python para describir capturas de pantalla de cuestionarios de opción múltiple.

---

## Utilidad: `quiz_image_describer.py`

Módulo Python que permite:

1. **Describir** una imagen de cuestionario (modo descripción completa).
2. **Obtener solo la respuesta** correcta (modo "dame la respuesta nomás").

### Instalación de dependencias

```bash
pip install pytest   # solo para correr los tests
```

No requiere dependencias externas para el módulo en sí.

---

### API

#### `describe_image(payload) → str`

Devuelve una descripción en español del cuestionario: título, enunciado y todas las opciones, marcando la correcta con `✔`.

**Parámetros del `payload`:**

| Clave      | Tipo              | Descripción                                                            |
|------------|-------------------|------------------------------------------------------------------------|
| `title`    | `str`             | Título de la pregunta, p. ej. `"Pregunta 10"`                          |
| `question` | `str`             | Enunciado de la pregunta                                               |
| `options`  | `list[str]`       | Lista de textos de las opciones en orden                               |
| `answer`   | `int` o `str`     | Índice base-0 **o** texto (prefijo) de la opción correcta/seleccionada |

---

#### `answer_only(payload) → str`

Devuelve **únicamente** el texto de la opción correcta, útil cuando el usuario pide "dame la respuesta nomás".

---

#### `parse_text_block(text) → dict`

Convierte un bloque de texto plano (salida de OCR o modelo de visión) en el `payload` esperado por las funciones anteriores.

Formato esperado:
```
Pregunta 10
¿Qué necesita un administrador para poder restablecer una contraseña olvidada del router?
Servidor TFTP
Acceso a otro router
*Acceso físico al router*
Cable cruzado
```

Las líneas rodeadas de `*` se interpretan como la opción correcta.

---

### Ejemplos de uso

#### Modo descripción completa

```python
from quiz_image_describer import describe_image

payload = {
    "title": "Pregunta 10",
    "question": "¿Qué necesita un administrador para poder restablecer una contraseña olvidada del router?",
    "options": [
        "Servidor TFTP",
        "Acceso a otro router",
        "Acceso físico al router",
        "Cable cruzado",
    ],
    "answer": 2,
}

print(describe_image(payload))
```

**Salida:**
```
**Pregunta 10**

¿Qué necesita un administrador para poder restablecer una contraseña olvidada del router?

Opciones:
  ○ Servidor TFTP
  ○ Acceso a otro router
  ✔ Acceso físico al router
  ○ Cable cruzado
```

---

#### Modo "solo respuesta" (`answer_only`)

```python
from quiz_image_describer import answer_only

print(answer_only(payload))
```

**Salida:**
```
**Acceso físico al router**
```

---

#### Parsear texto plano y describir

```python
from quiz_image_describer import parse_text_block, describe_image, answer_only

texto = """
Pregunta 10
¿Qué necesita un administrador para poder restablecer una contraseña olvidada del router?
Servidor TFTP
Acceso a otro router
*Acceso físico al router*
Cable cruzado
"""

payload = parse_text_block(texto)
print(describe_image(payload))
print(answer_only(payload))
```

---

### Ejecutar los tests

```bash
python -m pytest tests/test_quiz_image_describer.py -v
```

Salida esperada: **30 tests passed**.

---

## Estructura del repositorio

```
ALGORITMO_9/
├── quiz_image_describer.py       ← módulo de descripción de imágenes
├── tests/
│   └── test_quiz_image_describer.py
├── README.md
│
│   # Ejercicios Java — estructuras de datos / grafos
├── EJERCICIO_1_Main
├── EJERCICIO_1_Graph
├── EJERCICIO_1_GraphLink
├── EJERCICIO_1_ListLinked
├── EJERCICIO_1_Node
├── EJERCICIO_1_Edge
├── EJERCICIO_1_EdgeObj
├── EJERCICIO_1_VertexObj
│
│   # Actividad 2
├── ACTIVIDAD_2_Main
├── ACTIVIDAD_2_Graph
├── ACTIVIDADA_2_GraphLink
├── ACTIVIDAD_2_ListLinked
├── ACTIVIDAD_2_Node
├── ACTIVIDAD_2_Edge
└── ACTIVIDAD_2_Vertex
```
