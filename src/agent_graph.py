from typing import Literal, List, Dict, TypedDict, Optional
from pydantic import BaseModel, Field
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import START, END, StateGraph
from src.rag_engine import llm, busqueda_de_respuestas_RAG

PROMPT_TRIAJE = """
Eres un especialista en triaje del Service Desk para el e-commerce BimBam Buy.
Analiza el mensaje del cliente o afiliado y evalúa su sentimiento, urgencia y acción a tomar.

Reglas de decisión:
- AUTO_RESOLVER: Preguntas claras sobre tiempos/costos de envío, garantías, devoluciones, FAQs o reglas del programa de afiliados.
- PEDIR_INFO: Mensajes imprecisos, saludos sin consulta o falta de contexto para entender qué necesita.
- ABRIR_TICKET: Solicitudes de excepciones, reclamos graves, aprobación de garantías especiales, problemas con pagos de afiliados o cuando pide hablar con un agente.

Reglas de urgencia:
- ALTA: Clientes muy enojados (sentimiento negativo), envíos perdidos, cobros duplicados o bloqueos de cuenta de afiliado.
- MEDIANA: Solicitudes de excepción, devoluciones fuera de plazo o dudas complejas.
- BAJA: Consultas informativas generales con tono neutro o positivo.
"""

class TriajeOut(BaseModel):
    decision: Literal["AUTO_RESOLVER", "PEDIR_INFO", "ABRIR_TICKET"]
    urgencia: Literal["BAJA", "MEDIANA", "ALTA"]
    sentimiento: Literal["NEGATIVO", "NEUTRO", "POSITIVO"]
    campos_faltantes: List[str] = Field(default_factory=list)

chain_de_triaje = llm.with_structured_output(TriajeOut)

def ejecutar_triaje(mensaje: str) -> Dict:
    salida: TriajeOut = chain_de_triaje.invoke([
        SystemMessage(content=PROMPT_TRIAJE),
        HumanMessage(content=mensaje)
    ])
    return salida.model_dump()

class AgentState(TypedDict, total=False):
    pregunta: str
    triaje: dict
    respuesta: Optional[str]
    citaciones: Optional[list]
    rag_exito: bool
    accion_final: str

def nodo_triaje(state: AgentState) -> AgentState:
    return {"triaje": ejecutar_triaje(state["pregunta"])}

def nodo_auto_resolver(state: AgentState) -> AgentState:
    res_rag = busqueda_de_respuestas_RAG(state["pregunta"])
    update: AgentState = {
        "respuesta": res_rag["respuesta"],
        "citaciones": res_rag["citaciones"],
        "rag_exito": res_rag["documentos_encontrados"]
    }
    if res_rag["documentos_encontrados"]:
        update["accion_final"] = "AUTO_RESOLVER"
    return update

def nodo_pedir_info(state: AgentState) -> AgentState:
    faltantes = state["triaje"].get("campos_faltantes", [])
    detalle = f" Por favor indícanos: {', '.join(faltantes)}." if faltantes else ""
    return {
        "respuesta": f"Necesitamos un poco más de contexto para ayudarte mejor.{detalle}",
        "citaciones": [],
        "accion_final": "PEDIR_INFO"
    }

def nodo_abrir_ticket(state: AgentState) -> AgentState:
    tri = state["triaje"]
    return {
        "respuesta": f"Hemos generado un ticket de soporte (Urgencia: {tri['urgencia']} | Sentimiento detectado: {tri['sentimiento']}). Un agente de BimBam Buy revisará tu caso: '{state['pregunta']}'.",
        "citaciones": [],
        "accion_final": "ABRIR_TICKET"
    }

def arista_decision_triaje(state: AgentState) -> str:
    decision = state["triaje"]["decision"]
    if decision == "AUTO_RESOLVER":
        return "rag"
    elif decision == "PEDIR_INFO":
        return "info"
    return "ticket"

def arista_decision_rag(state: AgentState) -> str:
    if state.get("rag_exito"):
        return "ok"
    keywords_ticket = ["aprobación", "aprobar", "excepción", "reclamo", "autorización", "ticket", "garantía"]
    if any(k in state["pregunta"].lower() for k in keywords_ticket):
        return "ticket"
    return "info"

# Construcción del grafo
workflow = StateGraph(AgentState)
workflow.add_node("triaje", nodo_triaje)
workflow.add_node("auto_resolver", nodo_auto_resolver)
workflow.add_node("pedir_info", nodo_pedir_info)
workflow.add_node("abrir_ticket", nodo_abrir_ticket)

workflow.add_edge(START, "triaje")
workflow.add_conditional_edges("triaje", arista_decision_triaje, {
    "rag": "auto_resolver",
    "info": "pedir_info",
    "ticket": "abrir_ticket"
})
workflow.add_conditional_edges("auto_resolver", arista_decision_rag, {
    "info": "pedir_info",
    "ticket": "abrir_ticket",
    "ok": END
})
workflow.add_edge("pedir_info", END)
workflow.add_edge("abrir_ticket", END)

grafo_bimbam = workflow.compile()
