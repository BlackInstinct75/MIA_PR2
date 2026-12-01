---
language:
  - es
license: cc-by-4.0
task_categories:
  - text-classification
  - question-answering
pretty_name: "Refranes y frases hechas del español (mini-evaluación)"
size_categories:
  - n<1K
tags:
  - spanish
  - idioms
  - phraseology
  - evaluation
  - llm
configs:
  - config_name: default
    data_files: casos.csv
---

# Refranes y frases hechas del español — mini-evaluación

## Descripción del dataset

Este dataset contiene **18 casos de prueba** para evaluar si un modelo de
lenguaje comprende **refranes y frases hechas del español**. Cada caso incluye
una entrada (lo que se le pide al modelo), la respuesta esperada de un hablante
competente y un **criterio de corrección** explícito.

El fenómeno elegido son las **unidades fraseológicas**: expresiones cuyo
significado **no se deduce de la suma de sus palabras**. «Estar en el ajo» no
significa estar dentro de un ajo, sino estar informado de un asunto. Esta
propiedad (la **no composicionalidad**) es precisamente lo que pone en apuros a
los modelos de lenguaje: cuando no reconocen la expresión, suelen interpretarla
en sentido literal o inventar un significado.

### Campos

| Campo | Tipo | Descripción |
|---|---|---|
| `id` | int | Número identificador del caso |
| `entrada` | string | Texto o instrucción que recibe el modelo |
| `respuesta_esperada` | string | Qué debería responder un hablante competente |
| `criterio` | string | Cómo se decide si la respuesta es correcta, parcial o incorrecta |
| `fenomeno` | string | Fenómeno evaluado (constante: `refranes y frases hechas`) |

## Cómo se diseñaron los casos

Los casos son originales. Cubren tareas distintas (explicar el significado,
completar un refrán, distinguir dos expresiones parecidas, reconocer una frase
en contexto, encontrar un equivalente que no sea una traducción literal) y tres
niveles de dificultad:

- **Fácil:** refranes y expresiones muy frecuentes.
- **Media:** expresiones frecuentes pero menos transparentes.
- **Difícil:** comparación fina entre expresiones, traducción no literal e
  ironía.

## Cómo se corrigen

Cada caso lleva su propio `criterio`, que fija de antemano qué cuenta como
respuesta **correcta**, **parcialmente correcta** o **incorrecta**. Ejemplo:

> Caso 6 — «Correcta: distingue con claridad confusión o desorden (*estar hecho
> un lío*) frente a agotamiento o destrozo (*estar hecho polvo*). Parcial:
> acierta solo una de las dos o las confunde. Incorrecta: asigna a ambas el
> mismo significado o inventa otros».

## Resultados obtenidos

Se evaluaron tres modelos de OpenRouter con el mismo *system prompt* y los
mismos parámetros (temperatura 0.0):

| Modelo | Tipo | % de aciertos |
|---|---|---|
| `openai/gpt-4o` | grande comercial | _[PENDIENTE]_ |
| `meta-llama/llama-3.3-70b-instruct` | pesos abiertos | _[PENDIENTE]_ |
| `mistralai/mistral-nemo` | pequeño (Mistral) | _[PENDIENTE]_ |

Las respuestas también se valoraron con un modelo juez (`anthropic/claude-3.5-sonnet`)
aplicando los mismos criterios. Los resultados detallados están en el
repositorio del proyecto.

## Limitaciones

- **Tamaño pequeño:** 18 casos no permiten extraer conclusiones estadísticas
  sólidas; sirven como evaluación cualitativa y como semilla para ampliar.
- **Variedad limitada:** el sesgo es hacia el español peninsular estándar; se
  incluyen pocos usos de variedades americanas o de otras lenguas cooficiales.
- **Criterio único de referencia:** el significado de algunas expresiones admite
  matices; los criterios reducen esa ambigüedad, pero no la eliminan.
- **Sesgo del autor:** los casos los ha diseñado una sola persona.

## Uso

```python
from datasets import load_dataset
ds = load_dataset("<usuario>/<nombre-dataset>")
print(ds["train"][0])
```

## Licencia

CC BY 4.0. Puedes usarlo citando la fuente.

## Cita

```bibtex
@misc{proyecto2_refranes,
  title  = {Refranes y frases hechas del español: mini-evaluación para modelos de lenguaje},
  author = {_[Tu nombre]_},
  year   = {2027},
  note   = {Dataset publicado en Hugging Face}
}
```
