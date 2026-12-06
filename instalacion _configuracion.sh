# Crear estructura del proyecto
cd ~
mkdir -p proyecto_piel/templates proyecto_piel/static/uploads proyecto_piel/dataset
cd proyecto_piel

# Crear y activar entorno virtual
python3 -m venv venv
source venv/bin/activate

# Instalar dependencias
pip install flask openai requests

# Comandos de ejecución y mantenimiento
python servidor.py            # Iniciar el servidor
sudo fuser -k 5000/tcp        # Matar proceso si el puerto 5000 está ocupado
hostname -I                   # Obtener la IP local del Arduino
sudo poweroff                 # Apagar el Arduino de forma segura