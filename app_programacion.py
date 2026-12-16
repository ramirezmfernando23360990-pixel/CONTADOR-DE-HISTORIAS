import os
import time
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
from groq import Groq

load_dotenv()

st.set_page_config(
    page_title="Asistente de Programacion IA",
    page_icon="💻",
    layout="wide"
)

if "resultados" not in st.session_state:
    st.session_state.resultados = {}

st.title("💻 Asistente de Programacion con IA")
st.markdown(
    "Envia tu solicitud de desarrollo a 3 modelos especializados en codigo "
    "y compara las soluciones en tiempo real"
)

st.sidebar.header("⚙️ Configuracion")

with st.sidebar.expander("📖 Que es Streamlit", expanded=False):
    st.markdown("""
    **Streamlit** es un framework de Python que permite crear aplicaciones web interactivas 
    sin necesidad de saber HTML, CSS ni JavaScript. Todo se escribe en Python puro.
    """)

with st.sidebar.expander("🎛️ Guia de la barra superior", expanded=False):
    st.markdown("""
    - **Rerun (R)**: Recarga toda la aplicacion desde cero.
    - **Auto rerun**: La app se recarga sola al guardar cambios.
    - **Clear cache (C)**: Borra datos almacenados.
    """)

with st.sidebar.expander("🌡️ Guia de Temperaturas", expanded=False):
    st.markdown("""
    - **0.0 - 0.2**: Respuestas exactas y deterministas (ideal para codigo).
    - **0.3 - 0.5**: Balance entre precision y fluidez.
    - **0.6 - 1.0**: Mayor creatividad, mayor riesgo de inventar datos.
    """)

with st.sidebar.expander("📊 Guia de Tokens", expanded=False):
    st.markdown("""
    - **~500 tokens**: Funciones cortas y scripts simples.
    - **~1000 - 1500 tokens**: Clases medianas y endpoints completos.
    - **~2000 - 4000 tokens**: Archivos completos y proyectos extensos.
    """)

st.sidebar.markdown("---")
st.sidebar.markdown("### 🌡️ Temperatura")
temperature = st.sidebar.slider("Temperatura", 0.0, 1.0, 0.2, 0.1)

st.sidebar.markdown("### 📊 Tokens Maximos")
max_tokens = st.sidebar.slider("Tokens Maximos", 500, 4000, 2000, 100)

st.sidebar.markdown("---")
st.sidebar.markdown("### 🎯 Tipo de Solucion")

suggestions = {
    "🌐 Desarrollo Web": "Crea una landing page responsive con HTML, CSS y JavaScript que tenga un formulario de contacto con validacion",
    "🔧 API REST / Backend": "Crea una API REST en Python con FastAPI que gestione usuarios (CRUD) con autenticacion JWT",
    "🗄️ Base de Datos / SQL": "Disena un esquema de base de datos para un sistema de e-commerce con usuarios, productos y pedidos",
    "📊 Ciencia de Datos / ML": "Escribe un script en Python que cargue un CSV, limpie datos faltantes y entrene un modelo con scikit-learn",
    "📱 App Movil": "Crea un componente de lista en React Native que muestre productos con precios y boton de agregar al carrito",
    "🐛 Depuracion de Codigo": "Analiza este codigo y arregla los errores usando manejo de excepciones",
    "📝 Explicacion de Conceptos": "Explica como funciona el patron de diseno MVC con un ejemplo practico en Python",
    "🏗️ Arquitectura de Software": "Disena la arquitectura de microservicios para una plataforma de streaming de video",
    "✨ Otro": "Escribe una funcion en Python que..."
}

system_prompts = {
    "🌐 Desarrollo Web": "Eres un desarrollador web senior. Proporciona codigo limpio, responsive y siguiendo mejores practicas.",
    "🔧 API REST / Backend": "Eres un desarrollador backend senior. Proporciona codigo robusto con validacion y manejo de errores.",
    "🗄️ Base de Datos / SQL": "Eres un DBA senior. Proporciona esquemas normalizados y consultas eficientes.",
    "📊 Ciencia de Datos / ML": "Eres un cientifico de datos senior. Proporciona codigo limpio con pandas y scikit-learn.",
    "📱 App Movil": "Eres un desarrollador movil senior. Proporciona codigo optimizado y responsive.",
    "🐛 Depuracion de Codigo": "Eres un experto en depuracion. Identifica la causa raiz y da una solucion limpia.",
    "📝 Explicacion de Conceptos": "Eres un educador tecnico senior. Usa ejemplos practicos claros.",
    "🏗️ Arquitectura de Software": "Eres un arquitecto de software senior. Considera escalabilidad y seguridad.",
    "✨ Otro": ""
}

task_type = st.sidebar.selectbox("Selecciona el tipo de desarrollo", list(suggestions.keys()))

if "prompt_suggestion" not in st.session_state:
    st.session_state.prompt_suggestion = ""

st.markdown("### 📝 Describe tu solicitud de desarrollo:")

if st.button("💡 Usar sugerencia"):
    st.session_state.prompt_suggestion = suggestions[task_type]

user_prompt = st.text_area(
    "Prompt",
    value=st.session_state.prompt_suggestion,
    height=150,
    placeholder=suggestions[task_type]
)

custom_system_prompt = None
if task_type == "✨ Otro":
    custom_system_prompt = st.text_area("System Prompt Personalizado", height=100)

if st.button("🚀 Solicitar Solucion a las 3 APIs", type="primary", use_container_width=True):
    if not user_prompt.strip():
        st.warning("⚠️ Por favor describe tu solicitud")
    else:
        if task_type == "✨ Otro" and custom_system_prompt and custom_system_prompt.strip():
            system_prompt = custom_system_prompt
        else:
            system_prompt = system_prompts.get(task_type, "Eres un desarrollador senior.")

        st.session_state.resultados = {}
        st.info("⏳ Consultando a los 3 modelos, por favor espera...")

        # 1. OPENROUTER
        try:
            start_time = time.time()
            client = OpenAI(api_key=os.getenv("OPENROUTER_API_KEY"), base_url="https://openrouter.ai/api/v1")
            response = client.chat.completions.create(
                model="openrouter/free",
                messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}],
                temperature=temperature,
                max_tokens=max_tokens
            )
            st.session_state.resultados["openrouter"] = {
                "answer": response.choices[0].message.content,
                "tokens": response.usage.total_tokens if response.usage else 0,
                "elapsed": time.time() - start_time,
                "error": None
            }
        except Exception as e:
            st.session_state.resultados["openrouter"] = {"error": str(e)}

        # 2. MISTRAL
        try:
            start_time = time.time()
            client = OpenAI(api_key=os.getenv("OPENROUTER_API_KEY"), base_url="https://openrouter.ai/api/v1")
            response = client.chat.completions.create(
                model="openrouter/free",
                messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}],
                temperature=temperature,
                max_tokens=max_tokens
            )
            st.session_state.resultados["mistral"] = {
                "answer": response.choices[0].message.content,
                "tokens": response.usage.total_tokens if response.usage else 0,
                "elapsed": time.time() - start_time,
                "error": None
            }
        except Exception as e:
            st.session_state.resultados["mistral"] = {"error": str(e)}

        # 3. GROQ
        try:
            start_time = time.time()
            client = Groq(api_key=os.getenv("GROQ_API_KEY"))
            response = client.chat.completions.create(
                model=[m.id for m in client.models.list().data if "whisper" not in m.id][0],
                messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}],
                temperature=temperature,
                max_tokens=max_tokens
            )
            st.session_state.resultados["groq"] = {
                "answer": response.choices[0].message.content,
                "tokens": response.usage.total_tokens if response.usage else 0,
                "elapsed": time.time() - start_time,
                "error": None
            }
        except Exception as e:
            st.session_state.resultados["groq"] = {"error": str(e)}

        st.success("✅ ¡Respuestas generadas!")

if st.session_state.resultados:
    st.markdown("### 📐 Diseno de visualizacion de respuestas")
    view_layout = st.radio(
        "Selecciona como quieres ver las respuestas:",
        ["Lado a lado (3 columnas)", "Apilado (Ancho completo)"],
        horizontal=True
    )
    st.markdown("---")

    def display_response(model_name, key):
        st.markdown(f"#### {model_name}")
        data = st.session_state.resultados.get(key)
        if not data:
            return
        if data.get("error"):
            st.error(f"❌ Error: {data['error']}")
            return
        st.success(f"✅ {data['elapsed']:.2f}s | {data['tokens']} tokens")
        with st.expander("🔍 Expandir / Contraer respuesta", expanded=True):
            st.markdown(data["answer"])

    if view_layout == "Lado a lado (3 columnas)":
        col1, col2, col3 = st.columns(3)
        with col1:
            display_response("🌐 OpenRouter", "openrouter")
        with col2:
            display_response("🧠 Mistral AI (Codestral)", "mistral")
        with col3:
            display_response("⚡ Groq (Llama 3.3 70B)", "groq")
    else:
        display_response("🌐 OpenRouter", "openrouter")
        st.divider()
        display_response("🧠 Mistral AI (Codestral)", "mistral")
        st.divider()
        display_response("⚡ Groq (Llama 3.3 70B)", "groq")
