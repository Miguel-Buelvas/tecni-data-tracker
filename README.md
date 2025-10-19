# Intelligent Data Tracker & Alert Simulator

> **Proyecto técnico para TecniRadiadores Colombia**  
> Simulación de un sistema de monitoreo de integridad de datos con respaldos automáticos y alertas.

## 📌 Descripción
Este script monitorea una carpeta crítica (`sample_data/`) y:
- Detecta archivos **nuevos, modificados o eliminados** usando hashes SHA-256.
- Genera **respaldos incrementales** con marca de tiempo.
- Registra toda la actividad en **logs diarios** (`logs/`).
- **Simula alertas por correo electrónico** (solo en consola, sin SMTP real).
- Guarda el estado de los archivos entre ejecuciones (`file_state.json`).

Ideal para entornos donde se requiere trazabilidad básica de cambios en documentos o reportes internos.

## 🛠️ Cómo usar
1. Asegúrate de tener Python 3.6+ instalado.
2. Ejecuta el script:
   ```bash
   python tracker.py