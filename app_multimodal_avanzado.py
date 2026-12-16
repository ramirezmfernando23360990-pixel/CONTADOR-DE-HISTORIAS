import os
import streamlit as st
from dotenv import load_dotenv
import google.generativeai as genai
from groq import Groq
from PIL import Image

load_dotenv()

st.set_page_config(page_title="Multimodal Avanzado", page_icon="🎨", layout="wide")

analysis_types = {
    "📝 Descripcion Detallada": {
        "description": "Analisis objetivo y exhaustivo de todos los elementos visibles",
        "system_prompt": "Eres un experto en analisis visual y descripcion detallada. Tu tarea es describir imagenes de forma objetiva, detallada y organizada.",
        "user_instruction": "Basandote en la descripcion de la imagen, genera una descripcion detallada y profesional organizada en secciones."
    },
    "📖 Contar una Historia": {
        "description": "Narrativa creativa basada en lo que muestra la imagen",
        "system_prompt": "Eres un escritor de cuentos cortos con gran imaginacion. Creas historias envolventes basadas en elementos visuales.",
        "user_instruction": "Basandote en la descripcion de la imagen, crea una historia corta original de 3 a 5 parrafos en tercera persona."
    },
    "🎭 Poema Creativo": {
        "description": "Poema original inspirado en las emociones de la imagen",
        "system_prompt": "Eres un poeta galardonado con sensibilidad artistica. Creas poemas originales y evocadores.",
        "user_instruction": "Basandote en la descripcion de la imagen, crea un poema original de 4 a 6 estrofas usando metaforas e imagenes sensoriales."
    },
    "💻 Analisis Tecnico (Programacion)": {
        "description": "Analisis enfocado en codigo, diagramas, arquitectura o contenido tecnico",
        "system_prompt": "Eres un ingeniero de software senior con experiencia en revision de codigo y arquitectura de sistemas.",
        "user_instruction": "Analiza la descripcion de la imagen como contenido tecnico indicando: 1. Identificacion, 2. Analisis, 3. Posibles mejoras, 4. Resumen."
    },
    "🎉 Ocio y Entretenimiento": {
        "description": "Contenido divertido: chistes, curiosidades, memes o datos interesantes",
        "system_prompt": "Eres un creador de contenido entretenido, con humor inteligente y conocimiento de cultura popular.",
        "user_instruction": "Genera contenido divertido: 1. Un chiste relacionado, 2. Una curiosidad, 3. Referencia pop, 4. Un titulo tipo meme."
    }
}

st.title("🎨 Multimodal Avanzado")
st.markdown("Sube una imagen, personaliza el tipo de analisis y obten resultados creativos generados por **Gemini** (vision) y **Groq** (texto especializado).")

def analyze_image_with_gemini(image_file, extra_context=None):
    try:
        genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
        modelos_flash = [
            m.name.replace("models/", "")
            for m in genai.list_models()
            if "generateContent" in m.supported_generation_methods
            and "flash" in m.name.lower()
            and "tts" not in m.name.lower()
            and "audio" not in m.name.lower()
            and "preview" not in m.name.lower()
        ]
        modelo_elegido = modelos_flash[0] if modelos_flash else "gemini-2.0-flash"
        model = genai.GenerativeModel(modelo_elegido)

        prompt = "Describe esta imagen en detalle. Menciona los elementos principales, colores, atmosfera, texturas, composicion y emociones. Se muy descriptivo."
        if extra_context and extra_context.strip():
            prompt += f"\n\nINFORMACION ADICIONAL DEL USUARIO:\n{extra_context}\nTen en cuenta esta informacion al describir."

        response = model.generate_content([prompt, image_file])
        return response.text
    except Exception as e:
        st.error(f"❌ Error con Gemini (Vision): {e}")
        return None

def generate_content_with_groq(description, analysis_type, extra_context=None):
    try:
        client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        modelos_groq = [
            m.id for m in client.models.list().data
            if ("llama" in m.id.lower() or "qwen" in m.id.lower()) and "guard" not in m.id.lower()
        ]
        modelo_elegido = modelos_groq[0] if modelos_groq else "llama-3.1-8b-instant"

        config = analysis_types[analysis_type]
        user_message = f"{config['user_instruction']}\n\nDESCRIPCION DETALLADA DE LA IMAGEN:\n{description}"
        if extra_context and extra_context.strip():
            user_message += f"\n\nCONTEXTO ADICIONAL DEL USUARIO:\n{extra_context}\nIncorpora este contexto naturalmente."

        response = client.chat.completions.create(
            model=modelo_elegido,
            messages=[
                {"role": "system", "content": config["system_prompt"]},
                {"role": "user", "content": user_message}
            ],
            max_tokens=800,
            temperature=0.8
        )
        return response.choices[0].message.content
    except Exception as e:
        st.error(f"❌ Error con Groq (Generacion): {e}")
        return None

st.markdown("### 📷 Paso 1: Sube una imagen")
uploaded_file = st.file_uploader("Elige una imagen (JPG, PNG)", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    image = Image.open(uploaded_file)
    st.image(image, caption="Imagen subida para analisis", width=450)

    st.markdown("---")
    st.markdown("### 🎯 Paso 2: Selecciona el tipo de analisis")
    analysis_options = list(analysis_types.keys()) + ["✨ Otro (Personalizado)"]
    selected_analysis = st.selectbox("Que tipo de contenido quieres generar?", analysis_options)

    if selected_analysis != "✨ Otro (Personalizado)":
        st.info(f"📌 {analysis_types[selected_analysis]['description']}")
    else:
        st.info("📌 Escribe tu propio tipo de analisis personalizado")

    custom_instruction = None
    if selected_analysis == "✨ Otro (Personalizado)":
        custom_instruction = st.text_area("Describe que tipo de analisis deseas:", height=100)

    st.markdown("---")
    st.markdown("### 📋 Paso 3: Contexto adicional (opcional)")
    use_extra_context = st.checkbox("Anadir informacion extra para enriquecer el analisis")
    extra_context = None
    if use_extra_context:
        extra_context = st.text_area("Informacion adicional sobre la imagen:", height=100)

    st.markdown("---")
    if st.button("🎨 Analizar imagen y generar contenido", type="primary", use_container_width=True):
        if selected_analysis == "✨ Otro (Personalizado)" and (not custom_instruction or not custom_instruction.strip()):
            st.error("❌ Debes escribir una instruccion personalizada")
            st.stop()

        with st.spinner("🔍 Paso 1: Analizando imagen con Google Gemini..."):
            description = analyze_image_with_gemini(image, extra_context)

        if description:
            with st.expander("📝 Descripcion base generada por Gemini (clic para ver)", expanded=False):
                st.info(description)

            with st.spinner(f"✨ Paso 2: Generando contenido con Groq ({selected_analysis})..."):
                if selected_analysis == "✨ Otro (Personalizado)":
                    analysis_types["✨ Otro (Personalizado)"] = {
                        "system_prompt": "Eres un asistente experto que genera contenido personalizado.",
                        "user_instruction": custom_instruction
                    }
                content = generate_content_with_groq(description, selected_analysis, extra_context)

            if content:
                st.markdown("---")
                st.markdown(f"### 🎭 Resultado Final: {selected_analysis}")
                st.success(content)

                download_data = f"TIPO DE ANALISIS: {selected_analysis}\n{'=' * 60}\n\n"
                if extra_context:
                    download_data += f"CONTEXTO ADICIONAL:\n{extra_context}\n{'=' * 60}\n\n"
                download_data += f"DESCRIPCION BASE (Gemini):\n{description}\n{'=' * 60}\n\nCONTENIDO GENERADO (Groq):\n{content}"

                st.download_button(
                    label="📥 Descargar analisis completo",
                    data=download_data,
                    file_name="analisis_multimodal_avanzado.txt",
                    mime="text/plain"
                )
