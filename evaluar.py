#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
evaluar.py — Proyecto 2: El robot lingüista
===========================================

Pasa los casos de `casos.csv` por varios modelos de OpenRouter y guarda sus
respuestas en `resultados.csv`. Después, un modelo juez valora esas mismas
respuestas aplicando los criterios de `casos.csv`.

Los casos, los criterios y la corrección humana son trabajo del autor del
proyecto. Este script solo automatiza la ejecución y el registro.

Uso
---
    # 1) Copia tu clave
    cp .env.example .env      # y edita .env

    # 2) (Opcional) comprueba el pipeline sin gastar API
    python evaluar.py --simular

    # 3) Ejecuta los modelos y, después, el juez
    python evaluar.py --modo all

    # Ejecutar solo una parte
    python evaluar.py --modo run      # solo respuestas de los modelos
    python evaluar.py --modo judge    # solo el juez (usa resultados.csv ya existente)

    # Probar con unos pocos casos
    python evaluar.py --modo run --limite 3

Requisitos
----------
    pip install -r requirements.txt
    Cuenta en OpenRouter y clave en la variable OPENROUTER_API_KEY (archivo .env).

Notas
-----
- Se usa el MISMO sistema y los MISMOS parámetros (temperatura, etc.) con todos
  los modelos para que la comparación sea justa.
- Los identificadores de modelo pueden cambiar. Verifícalos en
  https://openrouter.ai/models y edítalos en la tabla MODELOS si hace falta.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import random
import sys
import time
from pathlib import Path

# --------------------------------------------------------------------------- #
# Dependencias opcionales: avisamos con claridad si falta algo.
# --------------------------------------------------------------------------- #
try:
    import requests
except ImportError:  # pragma: no cover
    requests = None  # type: ignore

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:  # pragma: no cover
    # Si no está python-dotenv, intentamos leer .env a mano más abajo.
    pass


# --------------------------------------------------------------------------- #
# Configuración
# --------------------------------------------------------------------------- #
AQUI = Path(__file__).resolve().parent
RUTA_CASOS = AQUI / "casos.csv"
RUTA_RESULTADOS = AQUI / "resultados.csv"

API_URL = "https://openrouter.ai/api/v1/chat/completions"

# El mismo system prompt para TODOS los modelos.
SYSTEM_PROMPT = (
    "Eres un hablante nativo de español con formación lingüística. "
    "Responde de forma breve y directa a la pregunta sobre la expresión o el "
    "refrán. Si la tarea pide explicar un significado, explica el sentido "
    "figurado y no el literal. No des rodeos innecesarios."
)

# Los tres modelos que se comparan.
#   - un modelo grande comercial
#   - un modelo de pesos abiertos
#   - un modelo pequeño (de Mistral AI, la principal empresa europea)
MODELOS = [
    {"etiqueta": "gpt-4o",              "id": "openai/gpt-4o",                      "tipo": "grande comercial"},
    {"etiqueta": "llama-3.3-70b",       "id": "meta-llama/llama-3.3-70b-instruct",  "tipo": "pesos abiertos"},
    {"etiqueta": "mistral-nemo",        "id": "mistralai/mistral-nemo",             "tipo": "pequeño (Mistral)"},
]

# El modelo juez (modelo de decisión). Distinto a los anteriores.
JUEZ = {"etiqueta": "claude-3.5-sonnet", "id": "anthropic/claude-3.5-sonnet"}

# Parámetros comunes a todos los modelos.
TEMPERATURA = 0.0
MAX_TOKENS = 512
TIMEOUT = 90  # segundos
REINTENTOS = 3

# Columnas del CSV de resultados.
COLUMNAS = [
    "id", "modelo", "tipo_modelo", "entrada", "respuesta_esperada", "criterio",
    "respuesta_modelo",
    "correccion_humana", "justificacion_humana",
    "correccion_juez", "justificacion_juez",
]


# --------------------------------------------------------------------------- #
# Utilidades
# --------------------------------------------------------------------------- #
def morir(mensaje: str, codigo: int = 1) -> None:
    print(f"ERROR: {mensaje}", file=sys.stderr)
    sys.exit(codigo)


def _cargar_env_manual() -> None:
    """Carga .env a mano si python-dotenv no está instalado."""
    for ruta in (AQUI / ".env", AQUI.parent / ".env"):
        if ruta.exists():
            for linea in ruta.read_text(encoding="utf-8").splitlines():
                linea = linea.strip()
                if not linea or linea.startswith("#") or "=" not in linea:
                    continue
                clave, _, valor = linea.partition("=")
                clave, valor = clave.strip(), valor.strip().strip('"').strip("'")
                os.environ.setdefault(clave, valor)


def obtener_clave() -> str:
    _cargar_env_manual()
    clave = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not clave or clave.startswith("sk-or-v1-xxxx"):
        morir(
            "falta OPENROUTER_API_KEY. Copia proyecto2/.env.example a "
            "proyecto2/.env y escribe tu clave."
        )
    return clave


def leer_casos(ruta: Path, limite: int | None = None) -> list[dict]:
    if not ruta.exists():
        morir(f"no encuentro {ruta}")
    with ruta.open(encoding="utf-8", newline="") as f:
        filas = list(csv.DictReader(f))
    if not filas:
        morir(f"{ruta} está vacío")
    if limite:
        filas = filas[:limite]
    return filas


def guardar_resultados(filas: list[dict], ruta: Path) -> None:
    with ruta.open("w", encoding="utf-8", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=COLUMNAS)
        escritor.writeheader()
        for fila in filas:
            escritor.writerow({c: fila.get(c, "") for c in COLUMNAS})


def leer_resultados(ruta: Path) -> list[dict]:
    if not ruta.exists():
        morir(f"no encuentro {ruta}. Ejecuta antes: python evaluar.py --modo run")
    with ruta.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


# --------------------------------------------------------------------------- #
# Llamadas a la API
# --------------------------------------------------------------------------- #
def llamar_modelo(
    clave: str,
    modelo_id: str,
    system_prompt: str,
    user_prompt: str,
    temperatura: float,
    max_tokens: int,
    timeout: int,
) -> str:
    """Devuelve el texto de la respuesta. Lanza excepción si falla tras reintentos."""
    if requests is None:
        morir("falta la librería 'requests'. Instala: pip install -r requirements.txt")

    cabeceras = {
        "Authorization": f"Bearer {clave}",
        "Content-Type": "application/json",
    }
    referer = os.getenv("OPENROUTER_REFERER")
    if referer:
        cabeceras["HTTP-Referer"] = referer
        cabeceras["X-Title"] = "Proyecto 2 - El robot linguista"

    cuerpo = {
        "model": modelo_id,
        "temperature": temperatura,
        "max_tokens": max_tokens,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }

    ultimo_error = None
    for intento in range(1, REINTENTOS + 1):
        try:
            r = requests.post(API_URL, headers=cabeceras, json=cuerpo, timeout=timeout)
            if r.status_code == 200:
                datos = r.json()
                return datos["choices"][0]["message"]["content"].strip()
            # Errores recuperables: reintentamos.
            ultimo_error = f"HTTP {r.status_code}: {r.text[:300]}"
            if r.status_code in (429, 500, 502, 503, 504):
                time.sleep(2 * intento)
                continue
            break  # error no recuperable (401, 404...)
        except Exception as exc:  # noqa: BLE001
            ultimo_error = str(exc)
            time.sleep(2 * intento)

    raise RuntimeError(f"{modelo_id}: {ultimo_error}")


# --------------------------------------------------------------------------- #
# Modo simulación (sin API)
# --------------------------------------------------------------------------- #
def respuesta_simulada(caso: dict, modelo: dict) -> str:
    """Genera una respuesta falsa pero plausible para probar el pipeline."""
    random.seed(f"{caso['id']}-{modelo['etiqueta']}")
    if random.random() < 0.6:
        return f"[SIMULADO {modelo['etiqueta']}] {caso['respuesta_esperada']}"
    return f"[SIMULADO {modelo['etiqueta']}] (respuesta incorrecta de ejemplo para el caso {caso['id']})"


# --------------------------------------------------------------------------- #
# Paso 1: ejecutar los modelos
# --------------------------------------------------------------------------- #
def ejecutar(clave: str | None, casos: list[dict], simular: bool) -> list[dict]:
    filas: list[dict] = []
    total = len(casos) * len(MODELOS)
    hechos = 0
    for modelo in MODELOS:
        print(f"\n== Modelo: {modelo['etiqueta']} ({modelo['id']}) ==")
        for caso in casos:
            hechos += 1
            if simular:
                respuesta = respuesta_simulada(caso, modelo)
            else:
                try:
                    respuesta = llamar_modelo(
                        clave, modelo["id"], SYSTEM_PROMPT, caso["entrada"],
                        TEMPERATURA, MAX_TOKENS, TIMEOUT,
                    )
                except Exception as exc:  # noqa: BLE001
                    respuesta = f"[ERROR] {exc}"
                    print(f"  [{hechos}/{total}] caso {caso['id']}: {respuesta}")
                    filas.append(_fila(caso, modelo, respuesta))
                    continue
            print(f"  [{hechos}/{total}] caso {caso['id']}: {respuesta[:80]}...")
            filas.append(_fila(caso, modelo, respuesta))
    return filas


def _fila(caso: dict, modelo: dict, respuesta: str) -> dict:
    return {
        "id": caso["id"],
        "modelo": modelo["etiqueta"],
        "tipo_modelo": modelo["tipo"],
        "entrada": caso.get("entrada", ""),
        "respuesta_esperada": caso.get("respuesta_esperada", ""),
        "criterio": caso.get("criterio", ""),
        "respuesta_modelo": respuesta,
        "correccion_humana": "",
        "justificacion_humana": "",
        "correccion_juez": "",
        "justificacion_juez": "",
    }


# --------------------------------------------------------------------------- #
# Paso 2: el modelo juez
# --------------------------------------------------------------------------- #
PROMPT_JUEZ = """Eres un evaluador lingüístico riguroso y experto en español.

Vas a corregir la respuesta de un modelo de lenguaje aplicando EXACTAMENTE el
criterio de corrección que se te da. No añadas criterios nuevos.

CASO
- Enunciado: {entrada}
- Respuesta esperada (referencia, no la única válida): {esperada}
- Criterio de corrección: {criterio}

RESPUESTA DEL MODELO A EVALUAR
{respuesta}

Decide si la respuesta es "correcta", "parcialmente correcta" o "incorrecta"
según el criterio. Responde ÚNICAMENTE con un objeto JSON con esta forma:
{{"correccion": "correcta|parcialmente correcta|incorrecta", "justificacion": "una o dos frases"}}
"""


def juzgar(clave: str, filas: list[dict], simular: bool) -> list[dict]:
    print(f"\n== Modelo juez: {JUEZ['etiqueta']} ({JUEZ['id']}) ==")
    total = len(filas)
    for i, fila in enumerate(filas, 1):
        if not fila.get("respuesta_modelo") or fila["respuesta_modelo"].startswith("[ERROR]"):
            fila["correccion_juez"] = "no evaluable"
            fila["justificacion_juez"] = "El modelo no devolvió respuesta."
            continue
        if simular:
            veredicto = {"correccion": "correcta", "justificacion": "[SIMULADO] Coincide con el criterio."}
        else:
            prompt = PROMPT_JUEZ.format(
                entrada=fila.get("entrada", ""),
                esperada=fila.get("respuesta_esperada", ""),
                criterio=fila.get("criterio", ""),
                respuesta=fila.get("respuesta_modelo", ""),
            )
            try:
                crudo = llamar_modelo(
                    clave, JUEZ["id"], "Eres un evaluador lingüístico.", prompt,
                    0.0, 256, TIMEOUT,
                )
                veredicto = _parsear_veredicto(crudo)
            except Exception as exc:  # noqa: BLE001
                veredicto = {"correccion": "error", "justificacion": str(exc)}
        fila["correccion_juez"] = veredicto["correccion"]
        fila["justificacion_juez"] = veredicto["justificacion"]
        print(f"  [{i}/{total}] caso {fila['id']} ({fila['modelo']}): {veredicto['correccion']}")
    return filas


def _parsear_veredicto(crudo: str) -> dict:
    """Extrae el JSON de la respuesta del juez, aunque venga con texto alrededor."""
    texto = crudo.strip()
    if texto.startswith("```"):
        texto = texto.strip("`")
        texto = texto[texto.find("{"):]
    ini, fin = texto.find("{"), texto.rfind("}")
    if ini != -1 and fin != -1:
        try:
            datos = json.loads(texto[ini:fin + 1])
            correcta = str(datos.get("correccion", "")).lower()
            for valido in ("correcta", "parcialmente correcta", "incorrecta"):
                if valido in correcta:
                    return {"correccion": valido, "justificacion": str(datos.get("justificacion", ""))}
        except json.JSONDecodeError:
            pass
    return {"correccion": "indeterminado", "justificacion": crudo[:200]}


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def parsear_argumentos() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Evalúa casos lingüísticos con modelos de OpenRouter.")
    p.add_argument("--modo", choices=["run", "judge", "all"], default="all",
                   help="run = solo modelos; judge = solo juez; all = ambos (por defecto).")
    p.add_argument("--casos", type=Path, default=RUTA_CASOS, help="Ruta a casos.csv.")
    p.add_argument("--salida", type=Path, default=RUTA_RESULTADOS, help="Ruta a resultados.csv.")
    p.add_argument("--limite", type=int, default=None, help="Usa solo los primeros N casos.")
    p.add_argument("--simular", action="store_true",
                   help="No llama a la API; genera respuestas falsas para probar el pipeline.")
    return p.parse_args()


def main() -> None:
    args = parsear_argumentos()
    clave = None if args.simular else obtener_clave()

    if args.modo in ("run", "all"):
        casos = leer_casos(args.casos, args.limite)
        print(f"Casos cargados: {len(casos)} | Modelos: {len(MODELOS)}")
        filas = ejecutar(clave, casos, args.simular)
        guardar_resultados(filas, args.salida)
        print(f"\nRespuestas guardadas en {args.salida}")

    if args.modo in ("judge", "all"):
        filas = leer_resultados(args.salida)
        filas = juzgar(clave, filas, args.simular)
        guardar_resultados(filas, args.salida)
        print(f"\nValoraciones del juez guardadas en {args.salida}")

    print("\nListo. Rellena ahora las columnas 'correccion_humana' y "
          "'justificacion_humana' aplicando tú los criterios de casos.csv.")


if __name__ == "__main__":
    main()
