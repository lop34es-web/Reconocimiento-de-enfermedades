# servidor.py
import os
import sqlite3
import uuid
import base64
from datetime import datetime
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
from openai import OpenAI

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['DATASET_FOLDER'] = 'dataset'
app.config['MAX_CONTENT_LENGTH'] = 32 * 1024 * 1024

# ========== CONFIGURACIÓN DE LA API ==========
COMETAPI_KEY = "TU_API_KEY_DE_COMETAPI_AQUI"  # Reemplaza con tu token real
# =============================================

client = OpenAI(
    api_key=COMETAPI_KEY,
    base_url="https://api.cometapi.com/v1"
)

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['DATASET_FOLDER'], exist_ok=True)

def init_db():
    conn = sqlite3.connect('db.sqlite')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS detecciones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha TEXT, enfermedad TEXT, tipo TEXT, etapa TEXT, confianza REAL, imagen TEXT, detalles TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS enfermedades (
        id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT UNIQUE, tipo TEXT, etapa TEXT, descripcion TEXT
    )''')
    c.execute("INSERT OR IGNORE INTO enfermedades (nombre, tipo, etapa, descripcion) VALUES (?,?,?,?)",
              ("piel_sana", "Normal", "Sin lesiones", "Piel sin lesiones visibles. Color uniforme, textura suave."))
    c.execute("INSERT OR IGNORE INTO enfermedades (nombre, tipo, etapa, descripcion) VALUES (?,?,?,?)",
              ("piel_enferma", "Dermatosis", "Por determinar", "Presencia de lesión cutánea. Puede incluir eritema, descamación o ulceración."))
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/estado')
def estado():
    conn = sqlite3.connect('db.sqlite')
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM detecciones")
    total = c.fetchone()[0]
    c.execute("SELECT enfermedad, confianza, fecha, imagen, detalles FROM detecciones ORDER BY id DESC LIMIT 1")
    row = c.fetchone()
    conn.close()
    ultimo = {"enfermedad": "Sin detección", "confianza": 0, "fecha": "", "imagen": "", "detalles": ""}
    if row:
        ultimo = {"enfermedad": row[0], "confianza": round(row[1]*100,1) if row[1] else 0, "fecha": row[2], "imagen": row[3] if row[3] else "", "detalles": row[4] if row[4] else ""}
    return jsonify({"total": total, "ultimo": ultimo})

@app.route('/api/info/<nombre>')
def info_enfermedad(nombre):
    conn = sqlite3.connect('db.sqlite')
    c = conn.cursor()
    c.execute("SELECT nombre, tipo, etapa, descripcion FROM enfermedades WHERE nombre=?", (nombre,))
    row = c.fetchone()
    conn.close()
    if row:
        return jsonify({"nombre": row[0], "tipo": row[1], "etapa": row[2], "descripcion": row[3]})
    return jsonify({"error": "No encontrada"}), 404

@app.route('/api/historial')
def historial():
    conn = sqlite3.connect('db.sqlite')
    c = conn.cursor()
    c.execute("SELECT id, fecha, enfermedad, tipo, etapa, confianza, imagen FROM detecciones ORDER BY id DESC")
    filas = c.fetchall()
    conn.close()
    hist = [{"id": f[0], "fecha": f[1][11:19] if f[1] else "", "enfermedad": f[2], "tipo": f[3], "etapa": f[4], "confianza": round(f[5]*100,1) if f[5] else 0, "imagen": f[6] if f[6] else ""} for f in filas]
    return jsonify(hist)

@app.route('/api/predecir_imagen', methods=['POST'])
def predecir_imagen():
    if 'imagen' not in request.files: return jsonify({"error": "No se envió imagen"}), 400
    file = request.files['imagen']
    if file.filename == '': return jsonify({"error": "Archivo vacío"}), 400

    filename = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
    ruta_guardado = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(ruta_guardado)

    try:
        with open(ruta_guardado, "rb") as image_file:
            base64_image = base64.b64encode(image_file.read()).decode('utf-8')

        response = client.chat.completions.create(
            model="gpt-4o", 
            messages=[{"role": "user", "content": [{"type": "text", "text": "Analiza esta imagen de piel. Responde SOLO con una palabra: 'piel_sana' si parece piel normal, o 'piel_enferma' si tiene alguna lesión."}, {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}]}],
            max_tokens=10
        )
        
        respuesta_modelo = response.choices[0].message.content.strip().lower()
        
        if "sana" in respuesta_modelo or "normal" in respuesta_modelo:
            enfermedad = "piel_sana"
            confianza = 0.95
            detalles = "El análisis visual no detecta anomalías evidentes. Mantén una rutina de cuidado."
            recomendacion = "No se requiere acción inmediata. Si notas cambios, consulta a un dermatólogo."
        else:
            enfermedad = "piel_enferma"
            confianza = 0.85
            detalles = "Se detectan posibles signos de lesión cutánea. Puede ser de origen inflamatorio, infeccioso o de otro tipo."
            recomendacion = "⚠️ ATENCIÓN: Esta IA no es un diagnóstico médico. Acude a un especialista para una evaluación presencial. Hospitales de referencia: 1. Hospital General de México (CDMX) - Dermatología. 2. Hospital Infantil de México (CDMX) - Solo niños. 3. Hospital Gea González (CDMX). 4. Acude a tu clínica de IMSS/ISSSTE o al hospital general de tu ciudad."
            
    except Exception as e:
        return jsonify({"error": f"Error con CometAPI: {str(e)}"}), 500

    conn = sqlite3.connect('db.sqlite')
    c = conn.cursor()
    c.execute("INSERT INTO detecciones (fecha, enfermedad, tipo, etapa, confianza, imagen, detalles) VALUES (?,?,?,?,?,?,?)",
              (datetime.now().isoformat(), enfermedad, "Normal" if enfermedad=="piel_sana" else "Dermatosis", "Por determinar", confianza, filename, detalles))
    conn.commit()
    conn.close()

    return jsonify({"ok": True, "enfermedad": enfermedad, "confianza": confianza * 100, "imagen_url": f"/static/uploads/{filename}", "detalles": detalles, "recomendacion": recomendacion})

@app.route('/admin')
def admin():
    return '''<!DOCTYPE html><html><head><meta charset="utf-8"><title>Historial</title><meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>body{font-family:sans-serif;background:#0f172a;color:#e2e8f0;padding:20px;max-width:900px;margin:auto}h2{color:#38bdf8}a{color:#38bdf8;text-decoration:none;display:inline-block;margin-bottom:20px}
    .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:20px;margin-top:15px}
    .card{background:#1e293b;border:1px solid #334155;border-radius:12px;overflow:hidden;display:flex;flex-direction:column}
    .card img{width:100%;height:220px;object-fit:cover;border-bottom:1px solid #334155}.info{padding:16px}.info h4{margin:0 0 10px 0;color:#f8fafc}
    .info p{margin:6px 0;font-size:0.9rem;color:#cbd5e1}.badge{display:inline-block;padding:4px 10px;border-radius:20px;font-size:0.8rem;font-weight:bold;margin-bottom:10px}
    .sana{background:#14532d;color:#4ade80}.enferma{background:#450a0a;color:#f87171}</style></head><body>
    <a href="/">← Volver a la cámara</a><h2>📸 Historial de Detecciones</h2><div id="cont" class="grid"><p style="color:#94a3b8">Cargando...</p></div>
    <script>async function cargar(){try{const r=await fetch('/api/historial');const d=await r.json();const c=document.getElementById('cont');
    if(d.length===0){c.innerHTML='<p style="color:#94a3b8">No hay detecciones.</p>';return;}
    c.innerHTML=d.map(x=>{const s=x.enfermedad==='piel_sana';const cl=s?'sana':'enferma';const t=s?'Piel Sana':'Piel Enferma';const img=x.imagen?'/static/uploads/'+x.imagen:'';
    return `<div class="card">${img?`<img src="${img}">`:'<div style="height:220px;background:#334155"></div>'}<div class="info"><span class="badge ${cl}">${t} - ${x.confianza}%</span><h4>Hora: ${x.fecha}</h4><p>Tipo: ${x.tipo}</p><p>Etapa: ${x.etapa}</p></div></div>`}).join('');
    }catch(e){}}cargar();setInterval(cargar,3000);</script></body></html>'''

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)