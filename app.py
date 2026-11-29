import os
import streamlit as st
from src.agent_graph import grafo_bimbam

st.set_page_config(page_title="Service Desk - BimBam Buy", page_icon="🛍️", layout="wide")

st.title("🛍️ Asistente de Triaje y Políticas - BimBam Buy")
st.markdown("Consulta sobre envíos, garantías, devoluciones, FAQs o el programa de afiliados.")

# Inicializar variables de estado para controlar el texto y resultados
if "consulta_input" not in st.session_state:
    st.session_state.consulta_input = ""
if "ultimo_resultado" not in st.session_state:
    st.session_state.ultimo_resultado = None

def limpiar_conversacion():
    st.session_state.consulta_input = ""
    st.session_state.ultimo_resultado = None

# Barra lateral para gestión de documentos
with st.sidebar:
    st.header("📄 Base de Conocimiento")
    if os.path.exists("docs"):
        archivos = [f for f in os.listdir("docs") if f.endswith(".pdf")]
        st.write(f"Políticas cargadas ({len(archivos)}):")
        for a in archivos:
            st.caption(f"• {a}")

# Usamos st.form para permitir enviar tanto con la tecla ENTER como con el botón
with st.form(key="form_consulta", clear_on_submit=False):
    pregunta = st.text_input(
        "Escribe tu consulta aquí (presiona Enter o haz clic en Enviar):",
        key="consulta_input",
        placeholder="Ej: ¿Cuánto demora el envío estándar o cómo funciona la garantía?"
    )
    
    col_btn1, col_btn2, _ = st.columns([1.2, 1.5, 5])
    with col_btn1:
        enviar = st.form_submit_button("Enviar consulta", type="primary")
    with col_btn2:
        limpiar = st.form_submit_button("Limpiar / Nueva consulta", on_click=limpiar_conversacion)

# Procesar la consulta al presionar Enter o el botón Enviar
if enviar and pregunta.strip():
    with st.spinner("Analizando solicitud y consultando políticas..."):
        st.session_state.ultimo_resultado = grafo_bimbam.invoke({"pregunta": pregunta.strip()})

# Mostrar resultados si existen en la sesión
if st.session_state.ultimo_resultado:
    resultado = st.session_state.ultimo_resultado
    triaje = resultado["triaje"]
    
    st.divider()
    
    # Métricas de Triaje en columnas
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Decisión Triaje", triaje["decision"])
    col2.metric("Acción Final", resultado["accion_final"])
    col3.metric("Urgencia", triaje["urgencia"])
    col4.metric("Sentimiento", triaje["sentimiento"])
    
    st.subheader("Respuesta:")
    st.info(resultado["respuesta"])
    
    # Mensaje de seguimiento / cierre solicitado
    st.success(
        "📩 **Estamos gestionando su consulta.** Si necesita algo adicional, escríbalo en el campo de consulta; "
        "de lo contrario, a la brevedad posible un agente evaluador le dará la devolución vía email."
    )
    
    # Mostrar citaciones si RAG encontró documentos
    if resultado.get("citaciones"):
        with st.expander("📚 Ver fuentes consultadas en las políticas"):
            for i, doc in enumerate(resultado["citaciones"], 1):
                fuente = os.path.basename(doc.metadata.get("source", "Desconocido"))
                st.markdown(f"**Fragmento {i} ({fuente}):**")
                st.caption(doc.page_content)
