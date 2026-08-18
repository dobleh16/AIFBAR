# 📖 Guía Completa de Uso y Pruebas — AIFBAR SaaS

Esta guía te explica paso a paso cómo iniciar, probar y usar tanto el **Frontend (Dashboard React)** como el **Backend (FastAPI + Agente de IA)** en tu máquina local.

---

## 💻 PARTE 1: Cómo probar el Frontend (Dashboard React)

### Paso 1. Iniciar el servidor de desarrollo del Frontend
Abre una terminal en tu computadora y ejecuta:

```bash
cd /Users/heynnerherrera/Desktop/AIFBAR/aifbar/frontend
npm run dev
```

Verás una salida similar a esta:
```text
  VITE v8.2.1  ready in 250 ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
```

---

### Paso 2. Abrir el Dashboard en tu navegador
1. Abre tu navegador (Chrome, Safari, Firefox, Edge) e ingresa a:  
   👉 **`http://localhost:5173`**

2. Verás la pantalla de inicio de sesión **AIFBAR SaaS** con estética dark mode y glassmorphism.

3. Haz clic en el botón blanco **"Sign in with Google"**.
   - Se abrirá la ventana emergente de autenticación de Google.
   - Inicia sesión con tu cuenta de Google.
   - Al autenticarte, Firebase Auth te creará la sesión y te llevará de inmediato al **Dashboard principal**.

---

### Paso 3. Recorrido por las 5 pestañas del Panel

#### 1. 📊 Dashboard (Overview)
- **Qué verás**: Métricas de pedidos activos, ventas totales acumuladas, pedidos en cocina y entregas en camino.
- **Prueba**: Observa cómo los contadores se actualizan según los pedidos que registres.

#### 2. 🛍️ Live Orders (Pedidos en Tiempo Real)
- **Qué verás**: La lista/tarjetas de todos los pedidos recibidos.
- **Prueba de botones de estado**:
  - En cualquier pedido activo, haz clic en el botón naranja: **"Start Preparing 👨‍🍳"** (Cambia el estado a *En preparación*).
  - Haz clic en el botón: **"Mark On the Way 🛵"** (Cambia el estado a *En camino*).
  - Haz clic en el botón: **"Mark Delivered ✅"** (Marca el pedido como *Entregado*).
  - Si necesitas cancelar un pedido, haz clic en el ícono de la **X roja**.

#### 3. 🍽️ Menu Management (Gestión de Menú)
- **Prueba 1 — Crear Categoría**:
  1. Haz clic en el botón **"+ Add Category"**.
  2. Escribe el nombre (ejemplo: `Hamburguesas` o `Bebidas`) y guarda.
- **Prueba 2 — Agregar Platillo**:
  1. Haz clic en **"+ Add Dish"**.
  2. Selecciona la categoría recién creada.
  3. Ingresa el nombre (`Burger Clásica`), precio (`12.50`), descripción e ingredientes.
  4. Presiona **"Create Dish"**. El platillo aparecerá de inmediato en la tarjeta.
- **Prueba 3 — Control de Stock**:
  1. Haz clic en el botón verde **"Available"** de un platillo.
  2. Cambiará a **"Out of Stock"** (Agotado). El agente de IA automáticamente dejará de vender este plato hasta que lo reactives.

#### 4. 💬 WhatsApp Chats (Monitor e Intervención Humana)
- **Qué verás**: La lista de chats registrados por el bot de WhatsApp.
- **Prueba de Intervención**:
  - Selecciona un chat. Podrás ver el historial completo de mensajes entre el cliente y la IA.
  - Si un chat está en estado **Escalated (Alerta Roja)**, presiona **"Resolve & Resume Bot"** para resolver la inquietud del cliente y devolverle el control al bot.
  - Puedes escribir una respuesta manual en la barra inferior y presionar enviar.

#### 5. ⚙️ Settings (Configuración del Restaurante)
- Configura el nombre de tu negocio, tu moneda (`USD`, `COP`, `MXN`), el Phone Number ID de WhatsApp Meta y el **Monto Mínimo de Pedido** (ejemplo: `$15.00`).
- Guarda los cambios con el botón **"Save Settings"**.

---

## ⚙️ PARTE 2: Cómo iniciar y probar el Backend (FastAPI)

En otra ventana de la terminal, ejecuta:

```bash
cd /Users/heynnerherrera/Desktop/AIFBAR/aifbar/backend
source .venv/bin/activate
uvicorn app.main:app --reload --port 8080
```

### Probar la documentación Swagger interactiva
Abre en tu navegador:  
👉 **`http://localhost:8080/docs`**

Aquí puedes probar directamente todos los endpoints REST:
- `GET /health`: Verifica que el servidor está encendido.
- `GET /api/v1/webhook/whatsapp`: Simula el handshake de verificación de Meta.
- `GET /api/v1/menu/items`: Consulta los platillos del restaurante.

### Correr las Pruebas Automatizadas del Backend
En la terminal del backend ejecuta:
```bash
.venv/bin/pytest
```
Verás que pasan las 7 pruebas unitarias e integración con cero errores.

---

## 🧪 PARTE 3: Cómo simular un mensaje de WhatsApp en vivo (curl)

Puedes simular un mensaje de WhatsApp entrante enviado por Meta ejecutando este comando `curl` en tu terminal:

```bash
curl -X POST "http://localhost:8080/api/v1/webhook/whatsapp" \
  -H "Content-Type: application/json" \
  -H "x-hub-signature-256: sha256=MOCK" \
  -d '{
    "object": "whatsapp_business_account",
    "entry": [
      {
        "changes": [
          {
            "value": {
              "metadata": {"phone_number_id": "1029384756"},
              "contacts": [{"wa_id": "+573001234567", "profile": {"name": "Juan Perez"}}],
              "messages": [
                {
                  "from": "+573001234567",
                  "type": "text",
                  "text": {"body": "Hola, quiero ver el menú de hamburguesas"}
                }
              ]
            }
          }
        ]
      }
    ]
  }'
```

---

## 🎯 Resumen de Ejecución Rápida

| Componente | Comando Terminal | URL de Acceso |
|---|---|---|
| **Frontend Dashboard** | `cd frontend && npm run dev` | `http://localhost:5173` |
| **Backend API** | `cd backend && .venv/bin/uvicorn app.main:app --reload --port 8080` | `http://localhost:8080/docs` |
| **Pruebas Backend** | `cd backend && .venv/bin/pytest` | N/A |
| **Build Producción** | `cd frontend && npm run build` | N/A |
