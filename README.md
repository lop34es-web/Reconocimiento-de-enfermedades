# 🔬 Sistema de Detección Dermatológica con Arduino UNO Q e IA

![Python](https://img.shields.io/badge/Python-3.13-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.x-lightgrey.svg)
![Arduino](https://img.shields.io/badge/Hardware-Arduino%20UNO%20Q-teal.svg)
![IA](https://img.shields.io/badge/IA-CometAPI%20(GPT--4o)-purple.svg)

## 📖 Descripción del Proyecto
Sistema de visión artificial impulsado por Inteligencia Artificial que utiliza la cámara de un teléfono móvil o una imagen subida para analizar lesiones de piel. Alojado directamente en el **Arduino UNO Q**, clasifica la imagen como **"Piel Sana"** o **"Piel Enferma"**, guarda un historial clínico con las imágenes procesadas y proporciona recomendaciones médicas básicas y hospitales de referencia.

---

## 🏗️ Arquitectura y Flujo de Trabajo
1. **Captura:** El usuario accede a la interfaz web desde su laptop o celular (en la misma red) y captura una foto o sube un archivo.
2. **Procesamiento:** El Arduino (servidor Flask) recibe la imagen, la codifica en `Base64` y la envía a la **API de CometAPI** (modelo `gpt-4o`).
3. **Análisis IA:** La IA analiza los patrones visuales y devuelve la clasificación ("piel_sana" o "piel_enferma").
4. **Almacenamiento:** El Arduino guarda la imagen en su almacenamiento local y registra los datos (fecha, diagnóstico, confianza) en **SQLite**.
5. **Visualización:** El usuario ve el resultado y puede consultar la galería histórica de detecciones.

---

## ⚙️ Requisitos Previos
*   **Hardware:** Arduino UNO Q (Qualcomm QRB2210) y fuente de alimentación.
*   **Red:** El Arduino y el dispositivo de control (laptop/celular) deben estar en la **misma red WiFi**.
*   **API Key:** Cuenta en [CometAPI](https://www.cometapi.com/) con saldo disponible para el modelo `gpt-4o`.
*   **Entorno:** Debian Linux con Python 3.13.

---

## 🚀 Guía de Instalación y Configuración

### 1. Clonar el repositorio y crear el entorno virtual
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


COMETAPI_KEY = "TU_API_KEY_DE_COMETAPI_AQUI"


python servidor.py


hostname -I

