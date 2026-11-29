# 🛍️ Triaje-ECommerce-BimBam-Buy

Agente inteligente de **Service Desk y Triaje Automatizado** para el e-commerce **BimBam Buy**, construido con arquitectura **RAG (Retrieval-Augmented Generation)** y orquestación de flujos mediante **LangGraph**. 

El sistema evalúa automáticamente el **sentimiento**, **urgencia** e **intención** de las consultas de clientes y afiliados, resolviendo dudas directamente desde la base documental en PDF o escalando casos complejos mediante la apertura de tickets.

---

## 🚀 Características Principales

* **Triaje Inteligente con Salida Estructurada (Pydantic + Gemini):**
  * **Decisión:** `AUTO_RESOLVER` | `PEDIR_INFO` | `ABRIR_TICKET`
  * **Urgencia:** `BAJA` | `MEDIANA` | `ALTA`
  * **Análisis de Sentimiento:** `NEGATIVO` | `NEUTRO` | `POSITIVO`
* **Motor RAG Local con FAISS:** Indexación y búsqueda semántica sobre políticas internas en PDF:
  * Guía de tiempos y costos de envío.
  * Manual de garantía de productos.
  * Política de reembolsos y devoluciones.
  * Preguntas frecuentes (FAQs).
  * Programa de afiliados.
* **Orquestación con LangGraph:** Flujo condicional con validación de éxito de recuperación documental y respaldo (*fallback*) automático hacia apertura de ticket o solicitud de contexto.
* **Interfaz Web Interactiva:** Construida con **Streamlit** para visualización en tiempo real de métricas de triaje, respuestas y citaciones documentales.

---

## 🏗️ Arquitectura del Proyecto

```text
Triaje-ECommerce-BimBam-Buy/
├── .env                  # Variables de entorno (API Keys - Ignorado por Git)
├── .gitignore            # Exclusiones de control de versiones
├── requirements.txt      # Dependencias del proyecto (IA, Streamlit, OCI, Pytest)
├── README.md             # Documentación del proyecto
├── docs/                 # Políticas internas de BimBam Buy en formato .pdf
├── src/                  # Código fuente modular
│   ├── __init__.py
│   ├── rag_engine.py     # Carga de PDFs, embeddings y búsqueda vectorial FAISS
│   └── agent_graph.py    # Lógica de triaje, sentimiento y grafo LangGraph
├── tests/                # Suite de pruebas automatizadas
│   └── test_triaje.py    # Tests unitarios y de flujo con Pytest
└── app.py                # Aplicación principal en Streamlit
```

---

## 🛠️ Instalación y Configuración Local

### 1. Clonar el repositorio
```bash
git clone https://github.com
cd Triaje-ECommerce-BimBam-Buy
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
pip install -r requirements.txt
```

### 4. Configurar variables de entorno
Crea un archivo `.env` en la raíz del proyecto con tu clave de Google Gemini:
```env
GEMINI_API_KEY="tu_api_key_de_google_ai_studio"
```

### 5. Cargar documentos
Asegúrate de colocar los archivos `.pdf` correspondientes a las políticas de **BimBam Buy** dentro de la carpeta `docs/`.

---

## 🧪 Ejecución de Pruebas

Para verificar el correcto funcionamiento del clasificador de triaje, sentimiento y nodos de LangGraph:
```bash
pytest -v
```

---

## ▶️ Ejecución en Local

Inicia el servidor de Streamlit:
```bash
streamlit run app.py
```
La aplicación estará disponible en `http://localhost:8501`.

---

## ☁️ Despliegue en Oracle Cloud Infrastructure (OCI)

Este proyecto está preparado para ejecutarse en una instancia **OCI Compute (Ubuntu)** como servicio persistente:

1. **Reglas de Red (VCN):** Habilitar el puerto TCP `8501` en la *Security List* de la subred pública.
2. **Firewall del Sistema:**
   ```bash
   sudo iptables -I INPUT 6 -m state --state NEW -p tcp --dport 8501 -j ACCEPT
   sudo netfilter-persistent save
   ```
3. **Servicio `systemd` (`/etc/systemd/system/bimbambuy.service`):**
   ```ini
   [Unit]
   Description=Streamlit App Triaje E-Commerce BimBam Buy
   After=network.target

   [Service]
   User=ubuntu
   WorkingDirectory=/home/ubuntu/Triaje-ECommerce-BimBam-Buy
   Environment="PATH=/home/ubuntu/Triaje-ECommerce-BimBam-Buy/venv/bin"
   ExecStart=/home/ubuntu/Triaje-ECommerce-BimBam-Buy/venv/bin/streamlit run app.py --server.port 8501 --server.address 0.0.0.0
   Restart=always

   [Install]
   WantedBy=multi-user.target
   ```
4. **Activar servicio:**
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable bimbambuy
   sudo systemctl start bimbambuy
   ```

---

## 🛡️ Seguridad y Buenas Prácticas
* Nunca subas el archivo `.env` ni llaves privadas (`.pem` / `.key`) al repositorio.
* El índice vectorial (`faiss_index_bimbam/`) se genera localmente en la primera ejecución para optimizar tiempos de respuesta y consumo de API.
