# 🛍️ Triaje-ECommerce-BimBam-Buy

[![Live Demo](https://shields.io)](https://bimbambuy.144-22-231-88.nip.io/)
[![Python](https://shields.io)](https://python.org)
[![LangGraph](https://shields.io)](https://github.io)

Agente inteligente de **Service Desk y Triaje Automatizado** para el e-commerce **BimBam Buy**, construido con arquitectura **RAG (Retrieval-Augmented Generation)** y orquestación condicional de flujos mediante **LangGraph**.

El sistema evalúa automáticamente la **intención**, **urgencia** y **sentimiento** de las consultas de clientes y afiliados, resolviendo dudas directamente desde las políticas internas en PDF o escalando casos complejos mediante la apertura de tickets.

🚀 **Accede a la aplicación en vivo:** 👉 **[https://bimbambuy.144-22-231-88.nip.io/](https://bimbambuy.144-22-231-88.nip.io/)**

---

## 🎯 Características Principales

* **Triaje Inteligente con Salida Estructurada (Pydantic + Gemini 2.5 Flash):**
  * **Decisión:** `AUTO_RESOLVER` | `PEDIR_INFO` | `ABRIR_TICKET`
  * **Urgencia:** `BAJA` | `MEDIANA` | `ALTA`
  * **Análisis de Sentimiento:** `NEGATIVO` | `NEUTRO` | `POSITIVO`
* **Motor RAG Optimizado con FAISS:**
  * Indexación vectorial persistente en disco (`faiss_index_bimbam/`) y procesamiento por lotes (*batching*) para respetar límites de cuota de API.
  * Consulta semántica sobre políticas internas: guía de tiempos y costos de envío, manual de garantía de productos, política de reembolsos y devoluciones, FAQs y programa de afiliados.
* **Orquestación Condicional con LangGraph:** Flujo de nodos (`triaje` -> `auto_resolver` / `pedir_info` / `abrir_ticket`) con validación de recuperación documental y respaldo (*fallback*) automático.
* **Configuración Centralizada (`src/config.py`):** Gestión unificada de variables de entorno, modelos, puertos y rutas del proyecto.
* **Interfaz Web Interactiva (Streamlit):** Envío mediante botón o tecla `Enter` (`st.form`), limpieza de sesión (`st.session_state`), métricas en tiempo real, citaciones desplegables y aviso de seguimiento al usuario.

---

## 🏗️ Arquitectura del Proyecto

```text
Triaje-ECommerce-BimBam-Buy/
├── .env                  # Variables de entorno (API Keys y puerto - Ignorado por Git)
├── .gitignore            # Exclusiones de control de versiones
├── requirements.txt      # Dependencias (IA, Streamlit, OCI SDK, Pytest)
├── README.md             # Documentación técnica del proyecto
├── app.py                # Interfaz web principal en Streamlit
├── docs/                 # Políticas internas de BimBam Buy en formato .pdf
├── src/                  # Código fuente modular
│   ├── __init__.py
│   ├── config.py         # Configuración centralizada (.env, modelos y rutas)
│   ├── rag_engine.py     # Carga de PDFs, batching de embeddings y FAISS
│   └── agent_graph.py    # Lógica de triaje, sentimiento y grafo LangGraph
└── tests/                # Suite de pruebas automatizadas
    └── test_triaje.py    # Tests unitarios de clasificación y sentimiento con Pytest
```

---

## 🛠️ Instalación y Configuración Local

### 1. Clonar el repositorio
```bash
git clone https://github.com/rauldelfingallardo-afk/Triaje-ECommerce-BimBam-Buy.git
```

### 2. Crear y activar el entorno virtual
```bash
python -m venv venv

# En Windows:
venv\Scripts\activate

# En Linux / macOS:
source venv/bin/activate
```

### 3. Instalar dependencias
```bash
python -m pip install -r requirements.txt
```

### 4. Configurar variables de entorno
Crea un archivo `.env` en la raíz del proyecto:
```env
GEMINI_API_KEY="tu_api_key_de_google_ai_studio"
APP_PORT=8503
MODEL_LLM="gemini-2.5-flash"
MODEL_EMBEDDINGS="models/gemini-embedding-001"
```

### 5. Ejecutar pruebas y levantar en local
```bash
# Ejecutar suite de pruebas unitarias
python -m pytest -v

# Iniciar aplicación Streamlit
python -m streamlit run app.py --server.port 8503
```

---

## ☁️ Despliegue en Producción (OCI + Systemd + Nginx + SSL)

La aplicación corre de forma persistente en una instancia **Oracle Cloud Infrastructure (Ubuntu)** en el puerto interno `8503`, expuesta mediante **Nginx** como proxy inverso con soporte para WebSockets y certificado SSL gratuito de **Let's Encrypt** sobre **`nip.io`**.

* **URL Pública:** [https://bimbambuy.144-22-231-88.nip.io/](https://bimbambuy.144-22-231-88.nip.io/)
* **Servicio Linux:** `/etc/systemd/system/bimbambuy.service`
* **Proxy Inverso:** `/etc/nginx/sites-available/bimbambuy`

### Flujo de Actualización Continua (CI/CD Manual)
Cada vez que se suben cambios a `main` en GitHub:
```bash
cd ~/Triaje-ECommerce-BimBam-Buy
git pull origin main
sudo systemctl restart bimbambuy
```
