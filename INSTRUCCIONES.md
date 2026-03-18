# Guía de Instalación Paso a Paso

Sigue estos pasos en orden. No te saltes ninguno la primera vez.

---

## PASO 1 — Verificar Python

Abre la terminal:
- Windows: presiona Windows+R, escribe "cmd", Enter
- Mac: Cmd+Espacio, escribe "Terminal", Enter

Escribe esto y presiona Enter:

    python --version

Si ves "Python 3.9" o mayor, salta al Paso 2.
Si ves error o "Python 2.x", ve a https://www.python.org/downloads/ e instala la versión más reciente.
IMPORTANTE durante la instalación: activa "Add Python to PATH".

---

## PASO 2 — Descomprimir y ubicar la carpeta

1. Descarga el archivo pedidos_app.zip
2. Descomprímelo. Verás una carpeta pedidos_app con estos archivos:
   - app.py
   - requirements.txt
   - INSTRUCCIONES.md
   - static/index.html

3. Mueve esa carpeta a un lugar cómodo:
   - Windows: C:\Users\TuNombre\pedidos_app
   - Mac: /Users/TuNombre/pedidos_app

---

## PASO 3 — Abrir la terminal dentro de la carpeta

Windows:
1. Abre el Explorador de archivos
2. Navega hasta la carpeta pedidos_app
3. Haz clic en la barra de dirección (donde dice la ruta)
4. Escribe "cmd" y presiona Enter
   La terminal se abre ya dentro de esa carpeta.

Mac:
1. Abre Finder
2. Navega hasta la carpeta pedidos_app
3. Clic derecho sobre la carpeta -> "Nueva terminal en la carpeta"
   (Si no aparece: abre Terminal, escribe "cd " con espacio, arrastra la carpeta y Enter)

Verifica que estás en el lugar correcto escribiendo:
- Windows: dir
- Mac/Linux: ls

Debes ver app.py, requirements.txt, etc.

---

## PASO 4 — Instalar dependencias

En la terminal, escribe:

    pip install flask anthropic

Espera que termine (verás muchas líneas descargándose). Si da error, prueba:

    pip3 install flask anthropic

---

## PASO 5 — Obtener tu API Key de Anthropic

1. Ve a https://console.anthropic.com/
2. Crea cuenta gratuita o inicia sesión
3. En el menú izquierdo, busca "API Keys"
4. Clic en "Create Key", dale un nombre (ej: "pedidos")
5. Copia la key. Empieza con "sk-ant-..."
   GUÁRDALA en algún lugar seguro, solo se muestra una vez.

---

## PASO 6 — Configurar la API Key

Escribe esto en la terminal (reemplaza con tu key real):

Windows:
    set ANTHROPIC_API_KEY=sk-ant-XXXXXXXXXXXXXXXX

Mac/Linux:
    export ANTHROPIC_API_KEY=sk-ant-XXXXXXXXXXXXXXXX

IMPORTANTE: Esto dura solo mientras esa terminal esté abierta.
Cada vez que abras una terminal nueva, debes repetir este comando antes de iniciar la app.

Para hacerlo permanente (opcional):

  Windows:
  1. Busca "variables de entorno" en el menú inicio
  2. "Editar las variables de entorno del sistema"
  3. "Variables de entorno..." -> "Nueva" (en Variables de usuario)
  4. Nombre: ANTHROPIC_API_KEY  |  Valor: tu key
  5. Aceptar en todo y reiniciar la terminal

  Mac:
  1. En terminal escribe: nano ~/.zshrc
  2. Agrega al final: export ANTHROPIC_API_KEY=sk-ant-XXXXXX
  3. Guarda: Ctrl+X, luego Y, luego Enter
  4. Aplica: source ~/.zshrc

---

## PASO 7 — Iniciar la aplicación

En la terminal (dentro de pedidos_app, con la API key configurada):

    python app.py

Deberías ver:
    * Running on http://0.0.0.0:5000

La app está corriendo. NO cierres esta terminal mientras la uses.

---

## PASO 8 — Abrir en tu PC

Abre Chrome, Edge o Firefox y escribe:

    http://localhost:5000

Deberías ver la app con fondo oscuro y el título "Pedidos."

---

## PASO 9 — Abrir en tu celular

Tu PC y celular deben estar en el mismo WiFi.

Paso 9a — Encuentra la IP de tu PC:

  Windows (abre una terminal nueva sin cerrar la que tiene la app):
      ipconfig
  Busca "Dirección IPv4" bajo WiFi o Ethernet. Ejemplo: 192.168.1.105

  Mac:
      ifconfig | grep "inet "
  Busca la línea "inet 192.168.x.x" (ignora la 127.0.0.1)

Paso 9b — Abre en el celular:
  En el navegador del celular escribe:
      http://192.168.1.105:5000
  (reemplaza con tu IP real)

Paso 9c — Guárdala como acceso directo:
  Android Chrome: menú (3 puntos) -> "Agregar a pantalla de inicio"
  iPhone Safari: botón compartir -> "Agregar a pantalla de inicio"

---

## USO DIARIO

Cada noche (ingresar pedidos):
1. Abre terminal, navega a pedidos_app, configura API key
2. Escribe: python app.py
3. Abre la app en tu celular
4. Por cada mensaje del grupo de WhatsApp:
   - Escribe el nombre de quien manda el pedido
   - Copia el texto de WhatsApp y pégalo en el campo
   - Presiona "Procesar lista"
   - Si aparece PANTALLA DE REVISIÓN: la IA tuvo dudas en algunos
     productos. Corrige los campos necesarios y presiona "Confirmar"
5. Repite para cada mensaje del grupo (pueden llegar a diferentes horas)

Mañana (al ir a comprar):
- Pestaña Listas -> filtra por proveedor para ver qué comprar en cada lugar

Al recibir productos:
- Desde el celular, pestaña Listas
- Toca cada producto conforme llega para marcarlo

Al terminar el día:
- Pestaña Resumen para ver qué llegó y qué faltó
- Botón "Nuevo día" para limpiar y empezar fresco mañana

---

## PANTALLA DE REVISIÓN (sistema anticontingencias)

Cuando la IA no está segura de cómo interpretar algo, NO guarda el dato y
te muestra una pantalla de revisión con los productos dudosos.

Verás para cada producto dudoso:
- El texto original como vino escrito
- La duda que tiene la IA (ej: "no reconozco este producto")
- Campos editables: nombre, cantidad, unidad, proveedor
- Botón Confirmar para guardar todo (los ok + los corregidos)
- Botón Cancelar si prefieres descartar ese mensaje

Esto evita que un mal entendido entre en las listas sin que lo revises.

---

## SOLUCIÓN DE ERRORES COMUNES

Error: "ModuleNotFoundError: No module named 'flask'"
-> Vuelve al Paso 4 y ejecuta: pip install flask anthropic

Error: "AuthenticationError" o "invalid api key"
-> Volviste a abrir la terminal sin configurar la API key
-> Repite el Paso 6 antes de ejecutar python app.py

Error: No se puede acceder desde el celular
-> Verifica que ambos estén en el mismo WiFi
-> Verifica que la IP sea la correcta (sin espacios)
-> Windows puede bloquear el puerto: busca "Firewall de Windows"
   -> "Permitir una aplicación a través del Firewall" -> agregar Python

La app carga pero no procesa mensajes
-> Revisa la terminal donde corre la app, busca errores en rojo
-> Lo más común: API key no configurada

---

## IDE RECOMENDADO (para ver o editar el código)

Visual Studio Code es ideal:
1. Descarga gratis en https://code.visualstudio.com/
2. Instala la extensión "Python" (panel de extensiones, ícono de bloques)
3. File -> Open Folder -> selecciona pedidos_app
4. Terminal integrada: Ctrl+ñ (Windows) o Ctrl+` (Mac)
5. Desde ahí ejecutas python app.py directamente

VS Code resalta errores, muestra autocompletado y hace todo más claro.
