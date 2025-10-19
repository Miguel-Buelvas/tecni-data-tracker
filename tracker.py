#!/usr/bin/env python3
"""
Intelligent Data Tracker & Alert Simulator
For TecniRadiadores Colombia – Internal Data Monitoring Tool

Features:
- Monitors a critical data folder
- Detects file changes using SHA-256 hashes
- Creates timestamped incremental backups
- Logs all activity with daily rotation
- Simulates email alerts (console output only)
- Generates a summary report

Author: Miguel Ángel Buelvas Ortega
"""
import os
import hashlib
import shutil
import json
from datetime import datetime
from pathlib import Path

# === CONFIGURACIÓN ===
DATA_DIR = "sample_data"
BACKUP_DIR = "backups"
LOG_DIR = "logs"
STATE_FILE = "file_state.json"

# Crear directorios si no existen
for d in [DATA_DIR, BACKUP_DIR, LOG_DIR]:
    Path(d).mkdir(exist_ok=True)

def get_file_hash(filepath):
    """Calcula el hash SHA-256 de un archivo."""
    hash_sha256 = hashlib.sha256()
    try:
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_sha256.update(chunk)
    except (OSError, IOError):
        return None
    return hash_sha256.hexdigest()

def load_state():
    """Carga el estado anterior de los archivos (hashes)."""
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            return json.load(f)
    return {}

def save_state(state):
    """Guarda el estado actual de los archivos."""
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)

def get_log_path():
    """Devuelve la ruta del archivo de log para hoy."""
    today = datetime.now().strftime("%Y-%m-%d")
    return os.path.join(LOG_DIR, f"tracker_{today}.log")

def log_message(message):
    """Escribe un mensaje en el log diario y en consola."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    full_msg = f"[{timestamp}] {message}"
    print(full_msg)
    with open(get_log_path(), "a", encoding="utf-8") as log:
        log.write(full_msg + "\n")

def simulate_email_alert(subject, body):
    """Simula el envío de un correo de alerta (solo imprime en consola)."""
    log_message("📧 ALERTA POR CORREO SIMULADA:")
    log_message(f"   Asunto: {subject}")
    log_message(f"   Cuerpo: {body}")
    log_message("   (En producción, esto se enviaría vía SMTP)")

def create_backup():
    """Crea un respaldo incremental con marca de tiempo."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_name = f"backup_{timestamp}"
    backup_path = os.path.join(BACKUP_DIR, backup_name)
    shutil.copytree(DATA_DIR, backup_path)
    return backup_name

def main():
    log_message("🔍 Iniciando escaneo de integridad de datos...")
    
    current_state = {}
    changed_files = []
    new_files = []
    deleted_files = []

    # Escanear archivos actuales
    current_files = set()
    for root, _, files in os.walk(DATA_DIR):
        for file in files:
            filepath = os.path.join(root, file)
            rel_path = os.path.relpath(filepath, DATA_DIR)
            current_files.add(rel_path)
            current_state[rel_path] = get_file_hash(filepath)

    # Comparar con estado anterior
    previous_state = load_state()
    previous_files = set(previous_state.keys())

    # Archivos nuevos o modificados
    for f in current_files:
        if f not in previous_files:
            new_files.append(f)
        elif current_state[f] != previous_state.get(f):
            changed_files.append(f)

    # Archivos eliminados
    deleted_files = list(previous_files - current_files)

    # Acciones según cambios
    if new_files or changed_files or deleted_files:
        log_message("🚨 ¡Se detectaron cambios en los datos críticos!")
        if new_files:
            log_message(f"   Nuevos: {', '.join(new_files)}")
        if changed_files:
            log_message(f"   Modificados: {', '.join(changed_files)}")
        if deleted_files:
            log_message(f"   Eliminados: {', '.join(deleted_files)}")

        # Crear respaldo
        backup_name = create_backup()
        log_message(f"💾 Respaldo creado: {backup_name}")

        # Simular alerta por correo
        subject = "[ALERTA] Cambios detectados en carpeta crítica - TecniRadiadores"
        body = (
            f"Se han detectado cambios en la carpeta '{DATA_DIR}' a las {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}.\n"
            f"- Nuevos: {len(new_files)}\n"
            f"- Modificados: {len(changed_files)}\n"
            f"- Eliminados: {len(deleted_files)}\n"
            f"Respaldo generado: {backup_name}"
        )
        simulate_email_alert(subject, body)
    else:
        log_message("✅ No se detectaron cambios. Los datos están intactos.")

    # Guardar estado actual
    save_state(current_state)
    log_message("💾 Estado actual guardado. Escaneo finalizado.")

if __name__ == "__main__":
    main()