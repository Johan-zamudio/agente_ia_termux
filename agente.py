import os
import re
import sys
import json
import requests
import subprocess

from pathlib import Path
from datetime import datetime

from config import CONFIG


class AgenteIA:

    def __init__(self):

        # Crear carpetas necesarias
        Path(CONFIG["scripts_dir"]).mkdir(
            parents=True,
            exist_ok=True
        )

        Path(CONFIG["logs_dir"]).mkdir(
            parents=True,
            exist_ok=True
        )

        Path(CONFIG["data_dir"]).mkdir(
            parents=True,
            exist_ok=True
        )

        # Historial conversación
        self.historial = [
            {
                "role": "system",
                "content": (
                    "Eres un generador de código Python para Android Termux. "
                    "Devuelve únicamente código Python funcional. "
                    "No expliques nada.  "
                    "No agregues texto extra. "
           	    "Responde corto y directo."
                )
            }
        ]

    # ─────────────────────────────────────

    def limpiar_codigo(self, texto):

        match = re.search(
            r"```(?:python)?\s*(.*?)```",
            texto,
            re.DOTALL
        )

        if match:
            return match.group(1).strip()

        return texto.strip()

    # ─────────────────────────────────────

    def generar(self, instruccion):

        self.historial.append({
            "role": "user",
            "content": instruccion
        })

        payload = {
            "model": CONFIG["modelo"],
            "messages": self.historial,
            "temperature": CONFIG["temperatura"],
            "max_tokens": CONFIG["max_tokens"]
        }

        response = requests.post(
            f"{CONFIG['base_url']}/chat/completions",
            json=payload,
            timeout=CONFIG["timeout_api"]
        )

        response.raise_for_status()

        data = response.json()

        contenido = data["choices"][0]["message"]["content"]

        self.historial.append({
            "role": "assistant",
            "content": contenido
        })

        codigo = self.limpiar_codigo(contenido)

        return codigo

    # ─────────────────────────────────────

    def guardar_script(self, codigo):

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        ruta = (
            Path(CONFIG["scripts_dir"])
            / f"script_{timestamp}.py"
        )

        ruta.write_text(
            codigo,
            encoding="utf-8"
        )

        return ruta

    # ─────────────────────────────────────

    def analizar_seguridad(self, codigo):

        patrones_peligrosos = [
            "os.remove",
            "shutil.rmtree",
            "subprocess.Popen",
            "os.system",
            "eval(",
            "exec(",
        ]

        alertas = []

        for patron in patrones_peligrosos:

            if patron in codigo:
                alertas.append(patron)

        return alertas

    # ─────────────────────────────────────

    def ejecutar(self, ruta_script):

        resultado = subprocess.run(
            [sys.executable, str(ruta_script)],
            capture_output=True,
            text=True,
            timeout=CONFIG["timeout_script"],
            env=os.environ.copy()
        )

        salida = resultado.stdout.strip()
        error = resultado.stderr.strip()

        if resultado.returncode == 0:
            return True, salida

        return False, error

    # ─────────────────────────────────────

    def corregir(self, error):

        prompt = f"""
El script generó este error:

{error}

Corrige el código.
Devuelve SOLO código Python válido.
"""

        return self.generar(prompt)

    # ─────────────────────────────────────

    def ciclo_completo(self, instruccion):

        codigo = self.generar(instruccion)

        if not codigo:
            return {
                "ok": False,
                "error": "No se pudo generar código"
            }

        alertas = self.analizar_seguridad(codigo)

        ruta = self.guardar_script(codigo)

        resultado = {
            "ok": True,
            "codigo": codigo,
            "ruta": str(ruta),
            "alertas": alertas
        }

        return resultado

    # ─────────────────────────────────────

    def limpiar_historial(self):

        self.historial = [
            {
                "role": "system",
                "content": (
                    "Eres un experto desarrollador Python para Android/Termux."
                )
            }
        ]
