# 🤖 AIFBAR — Agente de IA por WhatsApp para Restaurantes (SaaS)

Plataforma SaaS multi-tenant que permite a restaurantes automatizar la toma de pedidos vía WhatsApp mediante un Agente de IA (Claude 3.5 Sonnet con *Tool Calling*), sincronizado en tiempo real con un Panel de Administración Web en React.

---

## 🌟 Características Principales

- 📱 **Atención Conversacional 24/7**: El bot saluda, presenta el menú, resuelve dudas de ingredientes, valida cobertura de domicilio y procesa el pedido en lenguaje natural.
- 🛠️ **Arquitectura de Agente Determinística**: El LLM decide qué herramienta invocar, pero las reglas de negocio (precios, costos de envío, mínimos de pedido y montos) se ejecutan determinísticamente en el backend.
- ⚡ **Dashboard en Tiempo Real**: Panel React + TypeScript para dueños de restaurantes con listeners de Firestore (`onSnapshot`) para ver pedidos al instante y cambiar estados (Recibido → En preparación → En camino → Entregado).
- 👤 **Control de Escalación Humana**: El agente detecta cuando el cliente solicita hablar con una persona o muestra frustración y transfiere el chat al dashboard con alertamiento en vivo.
- 🔒 **Seguridad & Multi-Tenant**: Autenticación Google (Firebase Auth), validación de firmas `HMAC-SHA256` en webhooks de WhatsApp y aislamiento estricto de datos por restaurante.

---

## 🏗️ Arquitectura del Sistema

```
                         ┌─────────────────────────────────┐
                         │   Cliente (WhatsApp Messenger)  │
                         └────────────────┬────────────────┘
                                          │ (POST Webhook Meta)
                                          ▼
                         ┌─────────────────────────────────┐
                         │   FastAPI Webhook Handler       │
                         │   - Firma HMAC-SHA256           │
                         │   - Rate Limiter per Phone      │
                         └────────────────┬────────────────┘
                                          │ (Background Worker)
                                          ▼
                         ┌─────────────────────────────────┐
                         │   Claude 3.5 Sonnet Agent       │
                         │   (Anthropic Tool Calling Loop) │
                         └───────┬─────────────────┬───────┘
                                 │                 │
           ┌─────────────────────┘                 └─────────────────────┐
           ▼                                                             ▼
┌───────────────────────────┐                                 ┌───────────────────────────┐
│ Agent Tools Execution     │                                 │ Firestore Database        │
│ • consultar_menu          │ ◄─────────────────────────────► │ • restaurants/{id}/...    │
│ • calcular_total          │                                 │ • orders                  │
│ • crear_pedido            │                                 │ • menu_items              │
│ • consultar_estado_pedido │                                 │ • conversations           │
│ • verificar_zona_domicilio│                                 └─────────────▲─────────────┘
│ • escalar_a_humano        │                                               │
└───────────────────────────┘                                               │ (Realtime Sync)
                                                                            │
                                                              ┌─────────────┴─────────────┐
                                                              │ Dashboard Web (React)     │
                                                              │ • Live Order Feed         │
                                                              │ • Menu Management         │
                                                              │ • WhatsApp Chat Control   │
                                                              └───────────────────────────┘
```

---

## 🛠️ Tech Stack

### Backend
- **Lenguaje / Framework**: Python 3.11+, FastAPI (Async)
- **Agente de IA**: Anthropic Claude API (`claude-3-5-sonnet-20241022`)
- **Base de Datos**: Firebase Firestore (AsyncClient)
- **Mensajería**: WhatsApp Business Cloud API (Meta Graph API)
- **Logging & Seguridad**: `structlog` (JSON estructurado), `Pydantic v2`, Rate Limiting deslizante

### Frontend
- **Framework**: React 18 + TypeScript + Vite
- **Estilos**: Tailwind CSS v4 + Glassmorphism UI + Lucide Icons
- **Autenticación**: Firebase Auth (Google Sign-In)
- **Base de Datos en vivo**: Firebase Web SDK (`onSnapshot` listeners)

---

## 🚀 Guía de Instalación y Ejecución Local

### Prerrequisitos
- Python 3.11+
- Node.js 18+ & npm
- Cuenta en [Firebase Portal](https://console.firebase.google.com/)
- Cuenta en [Anthropic Console](https://console.anthropic.com/) (API Key)
- Cuenta de Desarrollador en [Meta for Developers](https://developers.facebook.com/)

---

### 1. Configuración del Backend

```bash
cd backend

# Crear entorno virtual
python3 -m venv .venv
source .venv/bin/activate

# Instalar dependencias
pip install -e ".[dev]"

# Configurar variables de entorno
cp .env.example .env
```

Edita `.env` con tus claves:
```ini
ANTHROPIC_API_KEY=sk-ant-xxx...
WHATSAPP_VERIFY_TOKEN=tu_token_de_verificacion_custom
WHATSAPP_APP_SECRET=tu_app_secret_de_meta
FIREBASE_SERVICE_ACCOUNT_PATH=/ruta/a/tu/service_account.json
FIREBASE_PROJECT_ID=tu-firebase-project-id
```

Iniciar servidor de desarrollo:
```bash
uvicorn app.main:app --reload --port 8080
```
La documentación Swagger estará disponible en `http://localhost:8080/docs`.

---

### 2. Configuración del Frontend

```bash
cd frontend

# Instalar dependencias
npm install

# Configurar variables de entorno (opcional)
# Crear archivo .env.local con las claves públicas de Firebase Web SDK
```

Iniciar cliente React:
```bash
npm run dev
```
Accede al panel en `http://localhost:5173`.

---

## 🧪 Pruebas Automatizadas

### Backend (Pytest)
```bash
cd backend
.venv/bin/pytest
```
Pasa todas las pruebas de cálculo de totales, extra de ingredientes, mínimos de pedido y validación HMAC de webhooks.

### Frontend Build Verification
```bash
cd frontend
npm run build
```
Valida la compilación estricta de TypeScript y genera los assets de producción en `frontend/dist`.

---

## 🐳 Despliegue en Producción (GCP Cloud Run)

El backend cuenta con un `Dockerfile` optimizado multi-stage.

```bash
# Construir imagen Docker
docker build -t gcr.io/tu-proyecto/aifbar-backend ./backend

# Subir a Google Container Registry / Artifact Registry
docker push gcr.io/tu-proyecto/aifbar-backend

# Desplegar en Cloud Run
gcloud run deploy aifbar-backend \
  --image gcr.io/tu-proyecto/aifbar-backend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

Configura en el panel de Meta Developer tu URL de Webhook:
`https://<tu-cloud-run-url>/api/v1/webhook/whatsapp`

---

## 🔒 Nota de Seguridad

⚠️ **IMPORTANTE**: Este repositorio tiene configurado `.gitignore` estricto para prevenir el envío accidental de credenciales, claves de API, tokens de servicio o archivos `.env`. Nunca subas las claves `service_account.json` ni tokens de producción al control de versiones.

---

## 📝 Licencia

Este proyecto está bajo la Licencia MIT.
