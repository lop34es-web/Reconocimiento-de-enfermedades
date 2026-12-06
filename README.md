#Sistema de Detección Dermatológica con Arduino UNO Q e IA

![Python](https://img.shields.io/badge/Python-3.13-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.x-lightgrey.svg)
![Arduino](https://img.shields.io/badge/Hardware-Arduino%20UNO%20Q-teal.svg)
![Status](https://img.shields.io/badge/Status-Completado-success.svg)

Este proyecto es un sistema de visión artificial impulsado por Inteligencia Artificial que utiliza la cámara de un teléfono móvil para analizar imágenes de piel. Mediante una interfaz web alojada directamente en el **Arduino UNO Q**, el sistema clasifica la piel como "Sana" o "Enferma", guarda un historial clínico con las imágenes procesadas y proporciona recomendaciones médicas básicas.

---

## Arquitectura del Sistema

1. El usuario accede a la interfaz web desde su laptop o celular (conectados a la misma red WiFi que el Arduino).
2. Captura una foto o sube un archivo.
3. El Arduino (servidor Flask) recibe la imagen y la envía en Base64 a la **API de CometAPI** (usando el modelo de visión `gpt-4o`).
4. La IA analiza la imagen y devuelve la clasificación.
5. El Arduino guarda la imagen en su almacenamiento local y registra los datos en una base de datos **SQLite**.
6. El usuario visualiza el diagnóstico y puede consultar la galería de detecciones en tiempo real.

---

##  Requisitos Previos

*   **Hardware:** Arduino UNO Q (Qualcomm QRB2210) y fuente de alimentación.
*   **Red:** El Arduino y el dispositivo de control (laptop/celular) deben estar en la misma red WiFi.
*   **API Key:** Una cuenta en [CometAPI](https://www.cometapi.com/) con saldo/crédito disponible.
*   **Entorno:** Debian Linux con Python 3.13.

---

##  Instalación y Configuración

### 1. Clonar el repositorio y crear el entorno
Abre una terminal en el Arduino UNO Q y ejecuta:

```bash
cd ~
git clone <URL_DE_TU_REPOSITORIO> proyecto_piel
cd proyecto_piel

# Crear y activar entorno virtual
python3 -m venv venv
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
