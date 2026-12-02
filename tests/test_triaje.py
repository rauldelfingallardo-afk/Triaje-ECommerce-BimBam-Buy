import pytest
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.agent_graph import ejecutar_triaje, grafo_bimbam

def test_triaje_auto_resolver():
    consulta = "¿Cuánto tiempo demora el envío estándar y cuál es su costo?"
    resultado = ejecutar_triaje(consulta)
    assert resultado["decision"] == "AUTO_RESOLVER"
    assert resultado["urgencia"] in ["BAJA", "MEDIANA"]
    assert resultado["sentimiento"] in ["NEUTRO", "POSITIVO"]

def test_triaje_abrir_ticket_sentimiento_negativo():
    consulta = "¡Estoy muy molesto! Mi paquete llegó roto y exijo hablar con un supervisor."
    resultado = ejecutar_triaje(consulta)
    assert resultado["decision"] == "ABRIR_TICKET"
    assert resultado["urgencia"] == "ALTA"
    assert resultado["sentimiento"] == "NEGATIVO"

def test_triaje_pedir_info():
    consulta = "Hola, tengo un problema."
    resultado = ejecutar_triaje(consulta)
    assert resultado["decision"] == "PEDIR_INFO"
    assert len(resultado["campos_faltantes"]) > 0
