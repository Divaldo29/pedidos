from flask import Flask, request, jsonify, send_from_directory
import json
import os
from datetime import datetime
import anthropic
from dotenv import load_dotenv
 
load_dotenv()  # Lee el archivo .env automáticamente
app = Flask(__name__, static_folder='static')

DATA_FILE = 'data/pedidos.json'
PRODUCTOS_FILE = 'data/productos.json'

os.makedirs('data', exist_ok=True)

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"fecha": "", "mensajes_raw": [], "pedidos_procesados": [], "listas": {}}

def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_productos():
    if os.path.exists(PRODUCTOS_FILE):
        with open(PRODUCTOS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    # Productos de ejemplo para iniciar
    return {
        "tomate": {"proveedor": "verduras", "categoria": "verduras"},
        "cebolla": {"proveedor": "verduras", "categoria": "verduras"},
        "ajo": {"proveedor": "verduras", "categoria": "verduras"},
        "papa": {"proveedor": "verduras", "categoria": "verduras"},
        "zanahoria": {"proveedor": "verduras", "categoria": "verduras"},
        "lechuga": {"proveedor": "verduras", "categoria": "verduras"},
        "apio": {"proveedor": "verduras", "categoria": "verduras"},
        "brocoli": {"proveedor": "verduras", "categoria": "verduras"},
        "espinaca": {"proveedor": "verduras", "categoria": "verduras"},
        "limon": {"proveedor": "frutas", "categoria": "frutas"},
        "naranja": {"proveedor": "frutas", "categoria": "frutas"},
        "mango": {"proveedor": "frutas", "categoria": "frutas"},
        "platano": {"proveedor": "frutas", "categoria": "frutas"},
        "manzana": {"proveedor": "frutas", "categoria": "frutas"},
        "pera": {"proveedor": "frutas", "categoria": "frutas"},
        "uva": {"proveedor": "frutas", "categoria": "frutas"},
        "pechuga": {"proveedor": "polleria", "categoria": "pollo"},
        "pollo entero": {"proveedor": "polleria", "categoria": "pollo"},
        "muslo": {"proveedor": "polleria", "categoria": "pollo"},
        "ala": {"proveedor": "polleria", "categoria": "pollo"},
        "molleja": {"proveedor": "polleria", "categoria": "pollo"},
        "higado de pollo": {"proveedor": "polleria", "categoria": "pollo"},
        "arroz": {"proveedor": "abarroteria", "categoria": "abarrotes"},
        "azucar": {"proveedor": "abarroteria", "categoria": "abarrotes"},
        "sal": {"proveedor": "abarroteria", "categoria": "abarrotes"},
        "aceite": {"proveedor": "abarroteria", "categoria": "abarrotes"},
        "fideos": {"proveedor": "abarroteria", "categoria": "abarrotes"},
        "harina": {"proveedor": "abarroteria", "categoria": "abarrotes"},
        "leche": {"proveedor": "abarroteria", "categoria": "abarrotes"},
        "mantequilla": {"proveedor": "abarroteria", "categoria": "abarrotes"},
        "queso": {"proveedor": "abarroteria", "categoria": "abarrotes"},
        "huevo": {"proveedor": "abarroteria", "categoria": "abarrotes"},
    }

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

def rebuild_listas(data):
    """Reconstruye las listas consolidadas a partir de todos los pedidos procesados."""
    listas = {"almacen": [], "verduras": [], "frutas": [], "polleria": [], "abarroteria": []}
    for pedido in data.get('pedidos_procesados', []):
        for item in pedido['items']:
            proveedor = item.get('proveedor', 'almacen')
            if proveedor not in listas:
                listas[proveedor] = []
            found = False
            for existing in listas[proveedor]:
                if existing['producto'] == item['producto']:
                    existing['cantidad'] += item['cantidad']
                    existing['origenes'] = existing.get('origenes', [])
                    if pedido['origen'] not in existing['origenes']:
                        existing['origenes'].append(pedido['origen'])
                    found = True
                    break
            if not found:
                nuevo = item.copy()
                nuevo['origenes'] = [pedido['origen']]
                listas[proveedor].append(nuevo)
    return listas

@app.route('/api/procesar_mensaje', methods=['POST'])
def procesar_mensaje():
    body = request.json
    mensaje = body.get('mensaje', '')
    origen = body.get('origen', 'Desconocido')

    if not mensaje.strip():
        return jsonify({"error": "Mensaje vacío"}), 400

    productos_db = load_productos()
    lista_productos = list(productos_db.keys())
    client = anthropic.Anthropic()

    prompt = f"""Eres un asistente que procesa listas de pedidos de restaurantes enviadas por WhatsApp.

Tu tarea es extraer cada producto pedido, la cantidad, la unidad y evaluar tu nivel de confianza en la interpretación.

Productos conocidos en el sistema:
{', '.join(lista_productos)}

Mensaje recibido de "{origen}":
---
{mensaje}
---

Responde ÚNICAMENTE con un JSON válido, sin markdown. Formato:
{{
  "items": [
    {{
      "producto": "nombre normalizado en minúsculas",
      "cantidad": número,
      "unidad": "kg/unidad/litro/gramo/etc",
      "original": "texto exacto como vino escrito",
      "confianza": "alta" | "media" | "baja",
      "duda": "describe brevemente la duda si confianza es media o baja, si no hay duda pon null"
    }}
  ],
  "origen": "{origen}"
}}

Reglas de confianza:
- "alta": nombre claro, cantidad clara, unidad clara. Ej: "2 kg tomate"
- "media": nombre reconocible pero con typo o abreviado, o unidad ambigua. Ej: "pchuga x3", "2 ceb"
- "baja": no reconoces el producto, la cantidad es ininteligible, o hay ambigüedad grave. Ej: "traeme lo de siempre", "xmtr 5"

Extrae TODOS los productos. No incluyas nada fuera del JSON."""

    try:
        # Llamada a la IA (Haiku es más rápido y barato para listas de productos)
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4000,
            messages=[{"role": "user", "content": prompt}]
        )

        # Extraer el texto de forma segura usando la propiedad .text
        raw_text = response.content[0].text.strip()
        
        # Limpiar etiquetas markdown si la IA las incluye por error
        raw_text = raw_text.replace('```json', '').replace('```', '').strip()
        
        # Intentar convertir el texto en un objeto JSON
        parsed = json.loads(raw_text)

    except json.JSONDecodeError as e:
        print(f"Error: La IA envió un JSON incompleto: {e}")
        return jsonify({"error": "La respuesta llegó cortada. Intenta enviar menos productos a la vez."}), 500
    except Exception as e:
        print(f"Error de conexión con la API: {e}")
        return jsonify({"error": "No se pudo conectar con la IA de Anthropic."}), 500


    # Separar items seguros de items con dudas
    items_ok = []
    items_revision = []

    for item in parsed['items']:
        nombre = item['producto'].lower()
        # Asignar proveedor
        if nombre in productos_db:
            item['proveedor'] = productos_db[nombre]['proveedor']
            item['categoria'] = productos_db[nombre]['categoria']
        else:
            item['proveedor'] = 'almacen'
            item['categoria'] = 'otros'
            # Si no está en la DB y confianza no es baja, bajar a media
            if item.get('confianza') == 'alta':
                item['confianza'] = 'media'
                item['duda'] = f'Producto "{nombre}" no está en la base de datos. ¿Es correcto y a qué proveedor pertenece?'

        item['checked'] = False

        if item.get('confianza') == 'baja' or item.get('confianza') == 'media':
            items_revision.append(item)
        else:
            items_ok.append(item)

    # Si hay items para revisar, NO guardar aún — devolver para revisión
    if items_revision:
        return jsonify({
            "success": True,
            "requiere_revision": True,
            "items_ok": items_ok,
            "items_revision": items_revision,
            "origen": origen,
            "mensaje_original": mensaje
        })

    # Todo ok, guardar directamente
    parsed['items'] = items_ok
    data = load_data()
    today = datetime.now().strftime('%Y-%m-%d')
    if data.get('fecha') != today:
        data = {"fecha": today, "mensajes_raw": [], "pedidos_procesados": [], "listas": {}}
    data['mensajes_raw'].append({"origen": origen, "texto": mensaje, "hora": datetime.now().strftime('%H:%M')})
    data['pedidos_procesados'].append(parsed)
    data['listas'] = rebuild_listas(data)
    save_data(data)

    return jsonify({
        "success": True,
        "requiere_revision": False,
        "items_encontrados": len(items_ok),
        "listas": data['listas']
    })

@app.route('/api/confirmar_revision', methods=['POST'])
def confirmar_revision():
    """Recibe los items corregidos por el usuario y los guarda."""
    body = request.json
    origen = body.get('origen', 'Desconocido')
    mensaje_original = body.get('mensaje_original', '')
    items_confirmados = body.get('items_confirmados', [])  # todos los items ya resueltos

    productos_db = load_productos()

    for item in items_confirmados:
        nombre = item['producto'].lower()
        item['producto'] = nombre
        if nombre in productos_db:
            item['proveedor'] = productos_db[nombre]['proveedor']
        # Si el usuario especificó proveedor manualmente, se respeta
        item['confianza'] = 'alta'
        item['duda'] = None
        item['checked'] = False

    pedido = {"items": items_confirmados, "origen": origen}
    data = load_data()
    today = datetime.now().strftime('%Y-%m-%d')
    if data.get('fecha') != today:
        data = {"fecha": today, "mensajes_raw": [], "pedidos_procesados": [], "listas": {}}
    data['mensajes_raw'].append({"origen": origen, "texto": mensaje_original, "hora": datetime.now().strftime('%H:%M')})
    data['pedidos_procesados'].append(pedido)
    data['listas'] = rebuild_listas(data)
    save_data(data)

    return jsonify({"success": True, "items_guardados": len(items_confirmados), "listas": data['listas']})

@app.route('/api/listas', methods=['GET'])
def get_listas():
    data = load_data()
    return jsonify(data)

@app.route('/api/toggle_item', methods=['POST'])
def toggle_item():
    body = request.json
    proveedor = body.get('proveedor')
    producto = body.get('producto')

    data = load_data()
    if proveedor in data.get('listas', {}):
        for item in data['listas'][proveedor]:
            if item['producto'] == producto:
                item['checked'] = not item.get('checked', False)
                break
    save_data(data)
    return jsonify({"success": True})

@app.route('/api/reset', methods=['POST'])
def reset():
    today = datetime.now().strftime('%Y-%m-%d')
    data = {"fecha": today, "mensajes_raw": [], "pedidos_procesados": [], "listas": {}}
    save_data(data)
    return jsonify({"success": True})

@app.route('/api/productos', methods=['GET'])
def get_productos():
    return jsonify(load_productos())

@app.route('/api/productos', methods=['POST'])
def add_producto():
    body = request.json
    productos = load_productos()
    nombre = body.get('nombre', '').lower().strip()
    proveedor = body.get('proveedor', 'almacen')
    categoria = body.get('categoria', 'otros')
    if nombre:
        productos[nombre] = {"proveedor": proveedor, "categoria": categoria}
        with open(PRODUCTOS_FILE, 'w', encoding='utf-8') as f:
            json.dump(productos, f, ensure_ascii=False, indent=2)
    return jsonify({"success": True})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
