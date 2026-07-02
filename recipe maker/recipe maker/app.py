# ---------------- MIDNIGHT CHEF AI RECIPE MAKER ----------------
import streamlit as st
import os
from dotenv import load_dotenv
from langchain_mistralai.chat_models import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# Load environment variables
load_dotenv()
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Midnight Chef AI",
    page_icon="🔪",
    layout="wide"
)

# ---------------- CUSTOM CSS (Midnight Slate & Neon Lime) ----------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=Space+Grotesk:wght@300;500;700&display=swap');

    :root {
        --bg-color: #05070A;
        --card-color: #0E1217;
        --accent-color: #CCFF00; /* Neon Lime */
        --text-color: #FFFFFF;
        --muted-color: #8A949E;
        --border-color: #1C2128;
    }

    .stApp {
        background-color: var(--bg-color);
        color: var(--text-color);
        font-family: 'Outfit', sans-serif;
    }

    /* Header Styling */
    .main-header {
        text-align: left;
        padding: 2rem 0;
        border-bottom: 1px solid var(--border-color);
        margin-bottom: 3rem;
    }

    .main-title {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 3.5rem;
        font-weight: 800;
        color: var(--accent-color);
        letter-spacing: -2px;
        margin: 0;
        line-height: 1;
    }

    .main-subtitle {
        font-size: 1rem;
        color: var(--muted-color);
        text-transform: uppercase;
        letter-spacing: 4px;
        margin-top: 0.5rem;
    }

    /* Search Container */
    .search-container {
        background-color: var(--card-color);
        border: 1px solid var(--border-color);
        border-radius: 20px;
        padding: 2rem;
        margin-bottom: 2rem;
    }

    /* Input Styling */
    .stTextInput > div > div > input {
        background-color: #161B22 !important;
        color: white !important;
        border: 1px solid var(--border-color) !important;
        border-radius: 12px !important;
        padding: 1rem 1.5rem !important;
        font-size: 1.1rem !important;
    }

    .stTextInput > div > div > input:focus {
        border-color: var(--accent-color) !important;
        box-shadow: 0 0 0 1px var(--accent-color) !important;
    }

    /* Button Styling */
    div.stButton > button:first-child {
        background-color: var(--accent-color);
        color: black;
        border-radius: 12px;
        padding: 0.8rem 2rem;
        font-weight: 700;
        font-size: 1rem;
        border: none;
        transition: all 0.2s ease;
        width: 100%;
        text-transform: uppercase;
    }

    div.stButton > button:first-child:hover {
        background-color: #B8E600;
        transform: translateY(-2px);
        box-shadow: 0 4px 20px rgba(204, 255, 0, 0.3);
    }

    /* Recipe Card */
    .recipe-card {
        background-color: var(--card-color);
        border: 1px solid var(--border-color);
        border-radius: 24px;
        padding: 3rem;
        margin-top: 2rem;
    }

    .recipe-title {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 2.5rem;
        font-weight: 700;
        color: var(--accent-color);
        margin-bottom: 1.5rem;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #080A0D;
        border-right: 1px solid var(--border-color);
    }

    .stSlider > div > div > div > div {
        background-color: var(--accent-color) !important;
    }

    /* Hide Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* Fix for layout spacing */
    .block-container {
        padding-top: 2rem !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown(f"<h2 style='color: var(--accent-color); font-family: Space Grotesk;'>CONFIG</h2>", unsafe_allow_html=True)
    st.markdown("---")
    
    servings = st.slider("SERVINGS", 1, 10, 4)
    cuisine = st.selectbox("CUISINE", ["Any", "Italian", "Japanese", "Mexican", "French", "Indian", "Thai"])
    difficulty = st.select_slider("DIFFICULTY", options=["Easy", "Medium", "Hard", "Chef Mode"])
    
    st.markdown("---")
    st.markdown("### DIETARY")
    is_vegan = st.checkbox("VEGAN")
    is_keto = st.checkbox("KETO")
    
    st.markdown("---")
    st.markdown("<p style='color: #444; font-size: 0.8rem;'>MIDNIGHT CHEF V1.0</p>", unsafe_allow_html=True)

# ---------------- MAIN CONTENT ----------------
st.markdown("<div class='main-header'>", unsafe_allow_html=True)
st.markdown("<h1 class='main-title'>MIDNIGHT CHEF</h1>", unsafe_allow_html=True)
st.markdown("<p class='main-subtitle'>AI-POWERED CULINARY ENGINE</p>", unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)

# Search Area
col1, col2 = st.columns([4, 1])
with col1:
    recipe_name = st.text_input("", placeholder="WHAT ARE WE COOKING?", label_visibility="collapsed")
with col2:
    generate_btn = st.button("GENERATE")

# ---------------- GENERATION ----------------
if generate_btn:
    if not recipe_name:
        st.error("ENTRY REQUIRED")
    elif not MISTRAL_API_KEY:
        st.error("API KEY MISSING")
    else:
        with st.spinner("EXECUTING RECIPE GENERATION..."):
            try:
                llm = ChatMistralAI(mistral_api_key=MISTRAL_API_KEY, model="mistral-large-latest")
                
                diet = []
                if is_vegan: diet.append("Vegan")
                if is_keto: diet.append("Keto")
                diet_str = ", ".join(diet) if diet else "None"

                prompt = ChatPromptTemplate.from_template(
                    """SYSTEM: Professional Chef AI.
                    TASK: Generate a high-quality recipe for {name}.
                    
                    PARAMETERS:
                    - Servings: {servings}
                    - Style: {cuisine}
                    - Difficulty: {difficulty}
                    - Dietary: {diet}

                    RESPONSE FORMAT:
                    1. **DESCRIPTION**: 1-2 sentence overview.
                    2. **INGREDIENTS**: List with precise volumes for {servings} people.
                    3. **EXECUTION**: Numbered step-by-step process.
                    4. **CHEF NOTES**: Pro-tip for perfection.

                    Use clean Markdown.
                    """
                )

                chain = prompt | llm | StrOutputParser()
                recipe_data = chain.invoke({
                    "name": recipe_name,
                    "servings": servings,
                    "cuisine": cuisine,
                    "difficulty": difficulty,
                    "diet": diet_str
                })

                # Result Display
                st.markdown("<div class='recipe-card'>", unsafe_allow_html=True)
                st.markdown(f"<div class='recipe-title'>{recipe_name.upper()}</div>", unsafe_allow_html=True)
                st.markdown(recipe_data)
                st.markdown("</div>", unsafe_allow_html=True)
                
                # Export
                st.download_button(
                    label="EXPORT RECIPE",
                    data=recipe_data,
                    file_name=f"midnight_{recipe_name.lower().replace(' ', '_')}.txt",
                    mime="text/plain"
                )

            except Exception as e:
                st.error(f"ERROR: {str(e)}")

# ---------------- FOOTER ----------------
st.markdown("<br><br><p style='color: #1C2128; font-size: 0.7rem;'>ENGINEERED BY MISTRAL AI</p>", unsafe_allow_html=True)
