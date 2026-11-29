#from langchain_classic.chains.combine_documents import create_stuff_documents_chain
import os
import time
from typing import Dict
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_classic.chains.combine_documents import create_stuff_documents_chain

# Importamos la configuración centralizada
from src.config import GEMINI_API_KEY, MODEL_LLM, MODEL_EMBEDDINGS, DOCS_DIR, INDEX_PATH

llm = ChatGoogleGenerativeAI(
    model=MODEL_LLM,
    temperature=0,
    google_api_key=GEMINI_API_KEY
)

modelo_embeddings = GoogleGenerativeAIEmbeddings(
    model=MODEL_EMBEDDINGS,
    google_api_key=GEMINI_API_KEY
)

def obtener_retriever():
    if os.path.exists(INDEX_PATH):
        vectorstore = FAISS.load_local(
            INDEX_PATH, 
            modelo_embeddings, 
            allow_dangerous_deserialization=True
        )
    else:
        docs = []
        for documento in DOCS_DIR.glob("*.pdf"):
            loader = PyMuPDFLoader(str(documento))
            docs.extend(loader.load())
        
        if not docs:
            raise ValueError(f"No se encontraron archivos PDF en: {DOCS_DIR}")

        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
        chunks = splitter.split_documents(docs)

        batch_size = 40
        vectorstore = None

        for i in range(0, len(chunks), batch_size):
            lote = chunks[i:i + batch_size]
            if vectorstore is None:
                vectorstore = FAISS.from_documents(lote, modelo_embeddings)
            else:
                vectorstore.add_documents(lote)
            
            if i + batch_size < len(chunks):
                time.sleep(65)

        vectorstore.save_local(INDEX_PATH)

    return vectorstore.as_retriever(
        search_type="similarity_score_threshold",
        search_kwargs={"score_threshold": 0.3, "k": 4}
    )

prompt_rag = ChatPromptTemplate.from_messages([
    ("system", """
    Eres el especialista en Soporte y Políticas de la tienda e-commerce BimBam Buy.
    Responde siempre de forma amable en español latinoamericano utilizando únicamente los conocimientos del contexto proporcionado.
    Si no hay información sobre la pregunta en el contexto, responde sólo 'No lo sé'.
    """),
    ("human", "Contexto: {context}.\nConsulta del usuario/afiliado: {input}")
])

document_chain = create_stuff_documents_chain(llm, prompt_rag)

def busqueda_de_respuestas_RAG(pregunta: str) -> Dict:
    retriever = obtener_retriever()
    documentos_relacionados = retriever.invoke(pregunta)

    if not documentos_relacionados:
        return {"respuesta": "No lo sé.", "citaciones": [], "documentos_encontrados": False}

    answer = document_chain.invoke({
        "input": pregunta,
        "context": documentos_relacionados
    })

    if answer.strip().rstrip(".!?") == "No lo sé":
        return {"respuesta": "No lo sé.", "citaciones": [], "documentos_encontrados": False}

    return {
        "respuesta": answer,
        "citaciones": documentos_relacionados,
        "documentos_encontrados": True
    }
