
# 🔬 Sistema de Detección Dermatológica Automatizada con Arduino UNO Q e Inteligencia Artificial

![Python](https://img.shields.io/badge/Python-3.13-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.x-lightgrey.svg)
![Arduino](https://img.shields.io/badge/Hardware-Arduino%20UNO%20Q-teal.svg)
![IA](https://img.shields.io/badge/IA-CometAPI%20(GPT--4o)-purple.svg)
![OS](https://img.shields.io/badge/OS-Debian%20Linux-orange.svg)
![Status](https://img.shields.io/badge/Status-Completado-success.svg)

---

## 📖 1. Descripción General del Proyecto

Este repositorio contiene el código fuente, la documentación y la arquitectura de un **Sistema de Detección Dermatológica Automatizada**. El proyecto aprovecha las capacidades de cómputo del **Arduino UNO Q** (basado en el SoC Qualcomm QRB2210) para actuar como un servidor web local y un nodo de procesamiento de imágenes.

A diferencia de los sistemas tradicionales que dependen de un hardware especializado, este sistema utiliza la **cámara de un teléfono inteligente o una laptop** como sensor de entrada, envía la imagen a través de una red local (LAN) al Arduino, y este se encarga de comunicarse con una API de visión artificial en la nube (**CometAPI - modelo GPT-4o**) para clasificar la lesión como *"Piel Sana"* o *"Piel Enferma"*.

Además de la clasificación, el sistema cuenta con un backend que almacena un historial clínico en una base de datos local **SQLite**, guarda las imágenes en el sistema de archivos, y despliega recomendaciones médicas y de atención hospitalaria en tiempo real.

---

## 🏗️ 2. Arquitectura y Flujo de Datos

El sistema está diseñado bajo una arquitectura **Cliente-Servidor** en red local:

1.  **Capa de Presentación (Frontend):**
    *   Interfaz web responsiva construida con HTML5, CSS3 y JavaScript vainilla.
    *   Utiliza la API de `MediaDevices` del navegador (etiqueta `<input type="file" capture="environment">`) para acceder a la cámara del dispositivo sin necesidad de instalar una aplicación nativa.
2.  **Capa de Lógica de Negocio (Backend):**
    *   Servidor web ligero montado sobre **Flask (Python 3.13)**.
    *   Recibe la imagen a través de una petición HTTP POST (`multipart/form-data`).
    *   Codifica la imagen en formato `Base64` para su transmisión segura a la API externa.
3.  **Capa de Inteligencia Artificial:**
    *   Integración con el SDK de OpenAI apuntando a los servidores de **CometAPI**.
    *   Utiliza el modelo multimodal `gpt-4o` con un *prompt* de sistema restringido para forzar una respuesta de clasificación cerrada.
4.  **Capa de Persistencia (Base de Datos):**
    *   Base de datos relacional **SQLite** local (`db.sqlite`) con dos tablas: `detecciones` (historial de imágenes) y `enfermedades` (catálogo de descripciones médicas).
    *   Almacenamiento físico de imágenes en el directorio `/static/uploads/`.

---

## ⚙️ 3. Requisitos Técnicos y Entorno

### Hardware Necesario
*   **Placa:** Arduino UNO Q (Qualcomm QRB2210).
*   **Alimentación:** Fuente de alimentación oficial USB-C (5V/3A) o Hub con Power Delivery.
*   **Sensor de Entrada:** Smartphone o Laptop con navegador web actualizado y cámara funcional.

### Software y Dependencias
*   **Sistema Operativo:** Debian Linux (preinstalado en el Arduino UNO Q).
*   **Lenguaje:** Python 3.13.
*   **Librerías Principales:**
    *   `Flask`: Microframework web para el enrutamiento y servidor HTTP.
    *   `openai`: Cliente oficial para la comunicación con la API de CometAPI.
    *   `requests`: Manejo de peticiones HTTP.
    *   `sqlite3`: Módulo nativo de Python para la base de datos.
*   **Red:** El Arduino y el dispositivo cliente deben estar conectados al mismo punto de acceso (Router WiFi o Hotspot).

---

## 🚀 4. Guía de Instalación y Despliegue

### Paso 4.1: Clonar el repositorio
Abra una terminal en el Arduino UNO Q (vía SSH o monitor físico) y ejecute:
```bash
cd ~
git clone <URL_DE_TU_REPOSITORIO> proyecto_piel
cd proyecto_piel
```

### Paso 4.2: Crear y activar el entorno virtual
Es una buena práctica aislar las dependencias del sistema operativo base:
```bash
python3 -m venv venv
source venv/bin/activate
```

### Paso 4.3: Instalar dependencias
Asegúrese de tener conexión a internet en el Arduino para descargar los paquetes desde PyPI:
```bash
pip install flask openai requests
```
*(Opcional: `pip install -r requirements.txt` si el archivo está incluido en el repo).*

### Paso 4.4: Configurar las credenciales de la API
Abra el archivo `servidor.py` con su editor de texto preferido (ej. `nano servidor.py`) y localice la constante:
```python
COMETAPI_KEY = "TU_API_KEY_DE_COMETAPI_AQUI"
```
Reemplace el texto entre comillas con el Token de acceso generado en su panel de [CometAPI](https://www.cometapi.com/console/token).

---

## 🏃 5. Ejecución y Operación del Sistema

### Iniciar el Servidor
Con el entorno virtual activado, ejecute:
```bash
python servidor.py
```
El servidor Flask iniciará y mostrará en consola las direcciones IP en las que está escuchando:
`* Running on http://192.168.1.245:5000`

### Obtener la dirección IP (si no se muestra)
Si necesita verificar la IP local del dispositivo para conectarse desde otro equipo:
```bash
hostname -I
```
Identifique la dirección que pertenece a la red local (generalmente inicia con `192.168.x.x` o `10.x.x.x`) e ignore las direcciones de Docker (`172.x.x.x`) o IPv6.

### Acceso desde el Cliente (Laptop / Celular)
1.  Conecte su laptop o celular a la misma red WiFi que el Arduino.
2.  Abra un navegador web (Chrome, Safari, Edge) e ingrese a: `http://<IP_DEL_ARDUINO>:5000`.
3.  **Análisis de Imagen:**
    *   Presione el botón **"Abrir Cámara"** (en móviles abre la cámara trasera) o **"Seleccionar Archivo"** (para buscar en la galería).
    *   Confirme la selección de la imagen. Verá una previsualización.
    *   Presione **"Analizar Foto"**. El sistema mostrará el estado de carga y posteriormente el diagnóstico.
4.  **Visualización de Historial:**
    *   Presione el botón morado **"📸 Ver Historial"** o acceda a `http://<IP>:5000/admin`.
    *   La galería se actualiza dinámicamente cada 3 segundos mediante un bucle `setInterval` en JavaScript, consultando el endpoint `/api/historial`.

---

## 🔌 6. Documentación de la API REST (Endpoints)

El servidor Flask expone las siguientes rutas para la comunicación entre el cliente y el servidor:

| Método | Endpoint | Content-Type | Descripción |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | `text/html` | Renderiza la interfaz principal (`templates/index.html`). |
| `GET` | `/admin` | `text/html` | Renderiza el panel de administración (historial de imágenes). |
| `POST` | `/api/predecir_imagen` | `multipart/form-data` | Recibe el archivo (`imagen`), interactúa con la IA, guarda en BD y retorna JSON. |
| `GET` | `/api/estado` | `application/json` | Retorna el total de detecciones y los datos de la última imagen procesada. |
| `GET` | `/api/historial` | `application/json` | Retorna un arreglo con todas las detecciones (ID, fecha, enfermedad, imagen). |
| `GET` | `/api/info/<nombre>` | `application/json` | Retorna la descripción médica de una enfermedad en específico desde SQLite. |

---

## 📁 7. Estructura del Repositorio

```text
proyecto_piel/
├── README.md              # Documentación técnica del proyecto
├── requirements.txt       # Dependencias de Python (flask, openai, requests)
├── servidor.py            # Código backend (Lógica, rutas, IA y BD)
├── db.sqlite              # Base de datos SQLite (se genera automáticamente)
├── static/
│   └── uploads/           # Directorio de almacenamiento físico de imágenes
└── templates/
    └── index.html         # Código Frontend (HTML, CSS, JS)
```

---

## 🛠️ 8. Solución de Problemas (Troubleshooting)

| Error / Problema | Causa Raíz | Solución |
| :--- | :--- | :--- |
| `401 - invalid token` | Token de CometAPI inválido, expirado o cuenta sin saldo. | Verifique la clave en `servidor.py` y el saldo en el panel de CometAPI. |
| `Port 5000 is in use` | Un proceso previo de Flask sigue corriendo en segundo plano. | Ejecute `sudo fuser -k 5000/tcp` para matar el proceso y reinicie el servidor. |
| La cámara no abre en el celular | El navegador bloquea la cámara en conexiones no seguras. | Asegúrese de acceder mediante `http://` en la red local, no `https://`. |
| No se visualizan imágenes en el historial | Permisos incorrectos en la carpeta de uploads. | Ejecute `chmod -R 777 static/uploads`. |
| Error de conexión en la IA | El Arduino perdió conexión a internet. | Verifique la conectividad ejecutando `ping -c 3 pypi.org`. |

### Apagado Seguro del Servidor y Hardware
1.  En la terminal donde corre el servidor, presione **`Ctrl + C`** para detener Flask de forma segura.
2.  Para apagar el sistema operativo del Arduino, ejecute: **`sudo poweroff`**.
3.  Espere a que el LED de la placa se apague por completo antes de retirar la alimentación.

---

## ⚠️ 9. Aviso Médico y Ético

> **IMPORTANTE:** Este sistema ha sido desarrollado con fines **académicos y de demostración tecnológica**. El modelo de Inteligencia Artificial (`gpt-4o`) no es un dispositivo médico certificado y no emite diagnósticos clínicos. Las recomendaciones y la información hospitalaria mostrada son de carácter informativo. Bajo ninguna circunstancia este sistema sustituye la evaluación presencial, los estudios clínicos o el criterio de un médico dermatólogo certificado. Si presenta anomalías en la piel, acuda de inmediato a un centro de salud.

---
*Documentación generada para el proyecto de Arduino UNO Q. Desarrollado con Python, Flask, SQLite e Inteligencia Artificial.*
```
