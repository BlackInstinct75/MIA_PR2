# Proyecto 2 — El robot lingüista

**Fenómeno evaluado:** refranes y frases hechas del español.
**Autor/a:** _[Tu nombre]_
**Fecha:** _[fecha]_
**Repositorio:** _[enlace a este repositorio]_
**Dataset en Hugging Face:** _[enlace al dataset]_

---

> **Nota sobre el uso de asistentes de IA.** Siguiendo el apartado «Uso de
> herramientas de IA» del enunciado, el script `evaluar.py`, la estructura del
> repositorio y el formato de las tablas se han preparado con ayuda de un agente
> de programación (OpenCode). **El fenómeno, los casos, los criterios, la
> corrección manual, la verificación de fuentes y el análisis son trabajo propio
> del autor** y se revisan y firman en la sección final. Los textos redactados
> como borrador se marcan con la etiqueta `[BORRADOR]` y deben revisarse antes
> de la entrega.

## Índice

1. [Elección del fenómeno](#1-elección-del-fenómeno)
2. [Diseño de los casos de prueba](#2-diseño-de-los-casos-de-prueba)
3. [Modelos y método](#3-modelos-y-método)
4. [Corrección: humana y con modelo juez](#4-corrección-humana-y-con-modelo-juez)
5. [Análisis de resultados](#5-análisis-de-resultados)
6. [Comparación con tablas de clasificación en español](#6-comparación-con-tablas-de-clasificación-en-español)
7. [Publicación del dataset](#7-publicación-del-dataset)
8. [Investigación con herramienta de investigación profunda](#8-investigación-con-herramienta-de-investigación-profunda)
9. [Verificación de las fuentes](#9-verificación-de-las-fuentes)
10. [Tres formas de mejorar los modelos en español](#10-tres-formas-de-mejorar-los-modelos-en-español)
11. [Contraste de la formación con fuentes reales](#11-contraste-de-la-formación-con-fuentes-reales)
12. [Reflexión final](#12-reflexión-final)
13. [Declaración de uso de herramientas de IA](#13-declaración-de-uso-de-herramientas-de-ia)

---

## 1. Elección del fenómeno

**Fenómeno elegido:** los **refranes y frases hechas** (unidades fraseológicas
del español).

### Por qué lo he elegido `[BORRADOR: revisa y hazlo tuyo]`

He elegido los refranes y las frases hechas porque son un caso de prueba ideal
para separar el *conocimiento de la forma* del *conocimiento del significado*.
Un modelo de lenguaje puede producir oraciones gramaticalmente impecables y,
sin embargo, equivocarse al interpretar una expresión cuyo significado no se
deduce de la suma de sus palabras. «Estar en el ajo» o «poner los pies en
polvorosa» no se entienden palabra por palabra: son unidades cuyo sentido es
convencional y compartido por la comunidad de hablantes.

Este fenómeno me interesa por tres razones:

1. **No composicionalidad.** El significado de la expresión no se sigue del
   significado literal de sus componentes. Esto ataca directamente un punto
   débil de los modelos: cuando no reconocen la expresión, tienden a
   interpretarla literalmente.
2. **Variación y cultura.** Muchos refranes tienen variantes regionales y su
   significado depende de un imaginario cultural (el ajo, el caballo, la cabra).
   Es un buen lugar para observar si un modelo entrenado mayoritariamente en
   inglés «traduce» mal la cultura.
3. **Frontera entre lo correcto y lo incorrecto.** Es fácil escribir un criterio
   de corrección preciso: la respuesta o captura el sentido figurado, o se queda
   en lo literal, o inventa. Eso permite corregir con objetividad.

### Qué espero que ocurra `[BORRADOR: revisa y hazlo tuyo]`

Espero un resultado escalonado:

- **Casos fáciles** (refranes muy frecuentes como «A quien madruga, Dios le
  ayuda» o «echar una mano»): deberían resolverlos bien todos los modelos,
  incluido el pequeño.
- **Casos de dificultad media** (expresiones frecuentes pero menos
  «transparentes»: «estar en el ajo», «poner los pies en polvorosa»): espero
  aciertos en el modelo grande y en el de pesos abiertos, y más fallos en el
  pequeño.
- **Casos difíciles** (comparación sutil entre dos expresiones, traducción de
  una expresión inglesa sin equivalente literal, ironía): espero que falle al
  menos uno de los modelos, probablemente el pequeño y quizá el de pesos
  abiertos.

Mi hipótesis de fondo: la dificultad **no** vendrá de la gramática, sino de la
**cobertura léxica y cultural**. Un modelo muy bueno en tareas escolares puede
tropezar con una expresión que casi no aparece en sus datos.

---

## 2. Diseño de los casos de prueba

He creado **18 casos** propios en `casos.csv`. Cada fila tiene las columnas
`id`, `entrada`, `respuesta_esperada`, `criterio` y `fenomeno`.

### Tipos de tarea

| Tipo de tarea | Casos | Qué exige |
|---|---|---|
| Explicar el significado de una expresión | 1, 2, 4, 7, 8, 9, 11, 14, 16, 17, 18 | Reconocer el sentido figurado |
| Completar un refrán | 3, 13 | Memoria del refrán exacto |
| Distinguir dos expresiones parecidas | 6 | Precisión semántica fina |
| Equivalencia entre lenguas | 10 | No traducir de forma literal |
| Reconocer una frase en contexto | 5, 15 | Desambiguar según el contexto |
| Paráfrasis de dos sinónimos | 12 | Agrupar por significado |

### Escala de dificultad

| Dificultad | Casos | Criterio |
|---|---|---|
| Fácil | 3, 12, 13, 16, 17 | Refranes y expresiones muy frecuentes |
| Media | 1, 2, 4, 7, 8, 9, 11, 14, 18 | Frecuentes pero menos transparentes |
| Difícil | 5, 6, 10, 15 | Comparación fina, traducción no literal o ironía |

### Cómo se corrige

Cada `criterio` dice exactamente qué cuenta como acierto y qué no. Ejemplo del
caso 6 (que comparo con el criterio «malo» del enunciado):

- ❌ Criterio inservible: «la respuesta es buena».
- ✅ Criterio real del caso 6: «Correcta: distingue con claridad confusión o
  desorden (*estar hecho un lío*) frente a agotamiento o destrozo (*estar hecho
  polvo*). Parcial: acierta solo una de las dos o las confunde. Incorrecta:
  asigna a ambas el mismo significado o inventa otros».

Esto es lo que hace corregible una evaluación lingüística: el criterio fija de
antemano qué se considera correcto, parcial o incorrecto.

> **Por qué este diseño necesita un lingüista.** `[BORRADOR: amplía con tu
> experiencia]` Para decidir si «poner los pies en polvorosa» está bien
> explicado hay que saber cuál es su significado convencional y distinguirlo de
> una interpretación plausible pero falsa. Un informático sin formación
> lingüística puede montar la infraestructura, pero no puede decidir *qué
> cuenta como entender el refrán*.

---

## 3. Modelos y método

Se comparan **tres modelos de tipos distintos** de OpenRouter:

| Etiqueta | ID del modelo | Tipo | Por qué |
|---|---|---|---|
| `gpt-4o` | `openai/gpt-4o` | grande comercial | Referente de modelo grande propietario |
| `llama-3.3-70b` | `meta-llama/llama-3.3-70b-instruct` | pesos abiertos | Modelo abierto grande y muy usado |
| `mistral-nemo` | `mistralai/mistral-nemo` | pequeño (Mistral) | Modelo pequeño de **Mistral AI**, empresa europea |

El **modelo juez** es `anthropic/claude-3.5-sonnet` (ver sección 4).

> Los identificadores de modelo cambian con el tiempo. Si alguno falla,
> actualízalo en la tabla `MODELOS` de `evaluar.py` consultando
> <https://openrouter.ai/models>.

**Justicia de la comparación.** A todos los modelos se les envía el *mismo*
`SYSTEM_PROMPT`, la *misma* temperatura (`0.0` para reducir la aleatoriedad),
el mismo `max_tokens` y la misma instrucción de usuario (el campo `entrada`).
Solo cambia el modelo.

### Cómo ejecutar

```bash
cd proyecto2
pip install -r requirements.txt
cp .env.example .env          # y escribe tu OPENROUTER_API_KEY
python evaluar.py --simular   # prueba sin gastar API
python evaluar.py --modo all  # ejecuta modelos y juez
```

---

## 4. Corrección: humana y con modelo juez

### Corrección humana

Aplico yo los criterios de `casos.csv` a cada respuesta y relleno las columnas
`correccion_humana` (correcta / parcialmente correcta / incorrecta) y
`justificacion_humana` cuando no es evidente.

> **Esta es tu corrección. Rellénala tú**, leyendo cada respuesta en
> `resultados.csv` a la luz del `criterio` del caso.

### Corrección con modelo juez

El script envía a un modelo de decisión la entrada, la respuesta esperada, el
criterio y la respuesta del modelo, y le pide un veredicto en JSON. El resultado
se guarda en `correccion_juez` y `justificacion_juez`.

### Comparación de las dos correcciones `[PENDIENTE]`

| Métrica | Valor |
|---|---|
| Acuerdos humano-juez | _[rellenar]_ |
| Desacuerdos | _[rellenar]_ |
| % de acuerdo | _[rellenar]_ |

**Casos de desacuerdo y quién tiene razón.** _[Analiza 2-3 desacuerdos concretos: ¿el juez fue demasiado indulgente? ¿Demasiado estricto? ¿Se dejó engañar por una respuesta larga y segura pero incorrecta?]_

---

## 5. Análisis de resultados

> Ejecuta el script, corrige y calcula los porcentajes. Aquí va la plantilla.

### 5.1 Porcentaje de aciertos por modelo `[PENDIENTE]`

| Modelo | Correctas | Parciales | Incorrectas | % aciertos (correctas/n) |
|---|---|---|---|---|
| gpt-4o | | | | |
| llama-3.3-70b | | | | |
| mistral-nemo | | | | |
| **Juez** | | | | |

### 5.2 Los tres fallos más interesantes `[PENDIENTE]`

Para cada uno: **entrada**, **respuesta del modelo** y **explicación del error**.

1. **Caso _\_\_ — [título].**
   - Entrada: _[...]_
   - Respuesta del modelo: _[...]_
   - Por qué es un error: _[...]_
2. **Caso _\_\_ — [título].** _[...]_
3. **Caso _\_\_ — [título].** _[...]_

### 5.3 Qué tienen en común los casos que fallan `[PENDIENTE]`

_[Hipótesis a comprobar: baja frecuencia de la expresión, sentido no
composicional, necesidad de contexto, traducción cultural...]_

### 5.4 Diferencias entre modelos grandes, abiertos y pequeños `[PENDIENTE]`

_[¿El grande falla menos? ¿El pequeño falla en expresiones poco frecuentes o
también en las fáciles? ¿El abierto se acerca al comercial?]_

### 5.5 Valoración del modelo juez `[PENDIENTE]`

_[¿Podría sustituir a una persona? ¿En qué acierta y en qué no? ¿Es fiable con
criterios sutiles?]_

---

## 6. Comparación con tablas de clasificación en español

### IberBench

IberBench evalúa modelos en las **lenguas de la península ibérica** (castellano,
catalán, gallego, euskera y portugués) con tareas diseñadas para esas lenguas.
Se publicó con modelos abiertos de entre ~100 M y 14 000 M de parámetros.

_[Comprueba en la ficha de IberBench en Hugging Face: ¿qué tareas incluye? ¿qué
mide exactamente? Busca la familia de Llama, de Mistral o de Qwen en la tabla y
contrasta con lo que tú has visto.]_

### Índice de español de Artificial Analysis

Incluye modelos comerciales recientes y los evalúa con **preguntas tipo test de
conocimiento general traducidas del inglés**.

_[Comprueba la posición de GPT-4o y de algún modelo abierto comparable.]_

### Qué mide cada cosa y por qué pueden discrepar `[BORRADOR: revisa y firma]`

Las tres evaluaciones miden cosas distintas:

- **Artificial Analysis** mide *conocimiento general enciclopédico* con preguntas
  de opción múltiple. Es un test de «cultura general», no de competencia
  lingüística fina.
- **IberBench** mide el rendimiento en tareas *diseñadas para lenguas
  ibéricas*, más cerca de la competencia real en esas lenguas, pero con modelos
  abiertos pequeños y medianos.
- **Mi evaluación** mide una competencia muy concreta: **comprender unidades
  fraseológicas no composicionales**. Es un test estrecho y profundo, no ancho.

Un modelo puede quedar arriba en una tabla de conocimiento general (sabe muchos
datos) y fallar con mi fenómeno (no reconoce el sentido figurado de una
expresión). **Conocer hechos y entender la lengua no son lo mismo.** Por eso las
tablas no se contradicen: miden dimensiones distintas.

---

## 7. Publicación del dataset

- **Enlace al dataset en Hugging Face:** _[pegar enlace]_
- **Licencia:** CC BY 4.0.
- **Contenido:** `casos.csv` (18 casos del fenómeno «refranes y frases hechas»).
- **Ficha:** copiada en [`ficha-dataset.md`](./ficha-dataset.md).

---

## 8. Investigación con herramienta de investigación profunda

- **Herramienta usada:** _[ChatGPT / Claude / Gemini / Perplexity]_
- **Por qué la he elegido:** _[razón]_

### 8a. Proyectos de colaboración lingüistas–informáticos `[PENDIENTE]`

- Enlace al informe/conversación: _[...]_
- Resumen de los casos concretos (internacionales y españoles): _[...]_

### 8b. Formación de un investigador en PLN `[PENDIENTE]`

- Enlace al informe/conversación: _[...]_
- Resumen: _[...]_

> **Guarda los enlaces.** Deben aparecer aquí y ser accesibles para el profesor.

---

## 9. Verificación de las fuentes

> Elige **al menos ocho afirmaciones con cita de cada informe**, abre cada fuente
> y comprueba si existe y si respalda la afirmación.

### 9.1 Informe A — colaboración lingüistas/informáticos

| Afirmación | Fuente citada | ¿Existe? | ¿Dice lo que afirma? | Comentario |
|---|---|---|---|---|
| _[afirmación]_ | _[url]_ | Sí/No | Sí/En parte/No | _[...]_ |
| | | | | |
| | | | | |
| | | | | |
| | | | | |
| | | | | |
| | | | | |
| | | | | |

### 9.2 Informe B — formación en PLN

| Afirmación | Fuente citada | ¿Existe? | ¿Dice lo que afirma? | Comentario |
|---|---|---|---|---|
| _[afirmación]_ | _[url]_ | Sí/No | Sí/En parte/No | _[...]_ |
| | | | | |
| | | | | |
| | | | | |
| | | | | |
| | | | | |
| | | | | |
| | | | | |

### 9.3 Resumen de la verificación `[PENDIENTE]`

| Resultado | Informe A | Informe B |
|---|---|---|
| Citas correctas | | |
| Citas inexactas («en parte») | | |
| Citas inexistentes | | |
| **Total verificadas** | | |

Conclusión: _[...]_

---

## 10. Tres formas de mejorar los modelos en español

> Usa **fuentes primarias** (fichas de modelo y de dataset en Hugging Face,
> artículos técnicos, notas oficiales), no solo noticias.

### 10.1 Entrenar un modelo propio desde cero — **ALIA** (BSC)

- Fuentes: _[ficha del modelo base y del modelo instruido en Hugging Face]_

| Pregunta | Respuesta |
|---|---|
| ¿Qué hacen los lingüistas? | _[...]_ |
| ¿Qué hacen los informáticos? | _[...]_ |
| Datos en español / lenguas cooficiales y proporción | _[...]_ |
| ¿Cómo se evalúa? ¿Qué dice IberBench? | _[...]_ |
| Ventajas | _[...]_ |
| Inconvenientes | _[...]_ |

**Ficha vs. prensa.** _[Compara lo que dicen los apartados de datos de
entrenamiento y limitaciones de la ficha oficial con lo que publicó la prensa
sobre el lanzamiento.]_

### 10.2 Adaptar un modelo abierto con datos de una lengua — **Latxa** (HiTZ, UPV/EHU)

- Fuentes: _[ficha del modelo en Hugging Face, artículo técnico]_

| Pregunta | Respuesta |
|---|---|
| ¿Qué hacen los lingüistas? | _[...]_ |
| ¿Qué hacen los informáticos? | _[...]_ |
| Datos en euskera y proporción | _[...]_ |
| ¿Cómo se evalúa? | _[...]_ |
| Ventajas | _[...]_ |
| Inconvenientes | _[...]_ |

### 10.3 Crear datos y evaluaciones abiertos en comunidad — **#Somos600M** (SomosNLP)

- Fuentes: _[tarjetas de dataset, publicación del proyecto]_

| Pregunta | Respuesta |
|---|---|
| ¿Qué hacen los lingüistas? | _[...]_ |
| ¿Qué hacen los informáticos? | _[...]_ |
| Datos y proporción de lenguas | _[...]_ |
| ¿Cómo se evalúa? | _[...]_ |
| Ventajas | _[...]_ |
| Inconvenientes | _[...]_ |

### 10.4 Valoración: cómo repartiría un presupuesto público `[BORRADOR: revísalo y firma]`

_[Argumenta tu decisión. Incluye OBLIGATORIAMENTE los argumentos de quien
defendería la opción que NO eliges.]_

---

## 11. Contraste de la formación con fuentes reales

### 11.1 Ofertas de empleo reales (mínimo 5) `[PENDIENTE]`

| Nº | Puesto | Empresa / enlace | Formación pedida | Competencias técnicas |
|---|---|---|---|---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
| 5 | | | | |

### 11.2 Planes de estudio (mínimo 2) `[PENDIENTE]`

| Institución | Titulación | Enlace | Asignaturas clave |
|---|---|---|---|
| | | | |
| | | | |

### 11.3 Qué dice el informe y qué dicen las fuentes reales `[PENDIENTE]`

_[Compara. ¿Coincide el informe con lo que piden las ofertas? ¿Qué formación
aparece en las ofertas que el informe no mencionaba?]_

---

## 12. Reflexión final

### ¿Qué parte de mi evaluación no podría haber hecho un informático sin conocimientos de lengua? `[PENDIENTE]`

_[Apóyate en ejemplos concretos: redactar criterios, decidir qué es el sentido figurado correcto, juzgar respuestas...]_

### ¿Qué parte no podría haber hecho un lingüista sin conocimientos de informática? `[PENDIENTE]`

_[Apóyate en: escribir el script, llamar a la API, gestionar el CSV, medir...]_

### ¿Confiaría en un informe de investigación profunda sin verificarlo? `[PENDIENTE]`

_[Conecta con lo que encontraste en la sección 9: ¿cuántas citas eran falsas o inexactas?]_

---

## 13. Declaración de uso de herramientas de IA

- **Agente de programación:** OpenCode, para generar `evaluar.py`, la estructura
  del repositorio y el formato de las tablas.
- **Trabajo propio:** elección del fenómeno, redacción de los 18 casos y sus
  criterios, corrección manual, verificación de fuentes, análisis y reflexión.
- **Investigación profunda:** la herramienta de la sección 8 se usó **solo** para
  la investigación, y sus afirmaciones se verificaron una a una en la sección 9.

---

## Anexo: estructura del repositorio

```
proyecto2/
├── README.md          ← este documento
├── casos.csv          ← 18 casos de prueba (fenómeno: refranes y frases hechas)
├── resultados.csv     ← respuestas de los modelos y su corrección
├── ficha-dataset.md   ← ficha del dataset (dataset card)
├── evaluar.py         ← script que pasa los casos por los modelos y el juez
├── requirements.txt   ← dependencias
└── .env.example       ← plantilla de la clave de OpenRouter (el .env real no se sube)
```
