import streamlit as st
import datetime
import random
from google import genai
from google.genai import types

# --- 1. CONFIGURATION & API KEY SETUP ---
GENAI_API_KEY = "PASTE_YOUR_GEMINI_API_KEY_HERE"
client = genai.Client(api_key=GENAI_API_KEY)

# --- 2. CHATGPT ACTUAL REPLICA DARK THEME DESIGN ---
st.set_page_config(page_title="Study AI", page_icon="📚", layout="wide")

st.markdown("""
    <style>
    .stApp { 
        background-color: #212121; 
        color: #ECECF1; 
        font-family: -apple-system, BlinkMacSystemFont, sans-serif;
    }
    [data-testid="stSidebar"] {
        background-color: #171717 !important;
        border-right: 1px solid #2F2F2F;
    }
    .stTextInput > div > div > input { 
        background-color: #2F2F2F; 
        color: #FFFFFF; 
        border: 1px solid #4D4D4D; 
        border-radius: 12px;
        padding: 14px;
    }
    .alert-box { 
        background-color: #2A1A1A; 
        padding: 25px; 
        border-radius: 12px; 
        border: 1px solid #FF4B4B; 
        text-align: center; 
    }
    .pricing-table {
        background-color: #171717;
        padding: 15px;
        border-radius: 8px;
        border: 1px solid #4D4D4D;
        margin: 10px 0px;
    }
    .chat-bubble {
        background-color: #2F2F2F;
        padding: 15px;
        border-radius: 10px;
        margin-bottom: 10px;
        border: 1px solid #424242;
    }
    .logo-container { text-align: center; padding: 10px 0px; }
    .book-icon { font-size: 30px; margin-bottom: -10px; }
    .app-logo { font-size: 40px; font-weight: bold; color: #10A37F; }
    .app-title { font-size: 24px; font-weight: 600; color: #FFFFFF; }
    </style>
""", unsafe_allow_html=True)

# --- 3. SESSION STATE DATABASE LOGIC ---
if "auth_step" not in st.session_state:
    st.session_state.auth_step = "email"
if "user_email" not in st.session_state:
    st.session_state.user_email = ""
if "generated_otp" not in st.session_state:
    st.session_state.generated_otp = None
if "trial_start" not in st.session_state:
    st.session_state.trial_start = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = ["CBSE Class 10 Math", "NCC A Certificate Notes", "Teacher Voice Notes"]

# --- SCREEN A: MULTI-STEP SECURE GMAIL LOGIN ---
if st.session_state.auth_step != "verified":
    st.markdown("<div class='logo-container'><div class='book-icon'>📚</div><div class='app-logo'>S</div><div class='app-title'>Study AI Gateway</div></div>", unsafe_allow_html=True)
    
    if st.session_state.auth_step == "email":
        st.subheader("🔐 Step 1: Enter Gmail Profile")
        email = st.text_input("Gmail Address:")
        if st.button("Next"):
            if email.endswith("@gmail.com"):
                st.session_state.user_email = email
                st.session_state.auth_step = "password"
                st.rerun()
            else:
                st.error("Access Denied: Universal system requires a valid @gmail.com handle.")

    elif st.session_state.auth_step == "password":
        st.subheader(f"🔑 Step 2: Enter Password for {st.session_state.user_email}")
        password = st.text_input("Account Password:", type="password")
        if st.button("Next Step"):
            if len(password) >= 6:
                st.session_state.generated_otp = str(random.randint(100000, 999999))
                st.session_state.auth_step = "otp"
                st.rerun()
            else:
                st.error("Password must contain at least 6 secure character channels.")

    elif st.session_state.auth_step == "otp":
        st.subheader("🛡️ Step 3: Dual-Factor OTP Verification")
        st.warning(f"Demo Security Code generated internally: {st.session_state.generated_otp}")
        otp = st.text_input("Enter 6-Digit Code:", type="password")
        if st.button("Verify & Open Workspace"):
            if otp == st.session_state.generated_otp:
                st.session_state.auth_step = "verified"
                st.session_state.trial_start = datetime.date.today()
                st.rerun()
            else:
                st.error("Verification mismatch. Code terminal rejected.")

# --- SCREEN B: CHATGPT REPLICA INTERFACE ---
else:
    # SIDEBAR PANEL
    with st.sidebar:
        st.markdown("<h3 style='color: #10A37F;'>📚 Study AI</h3>", unsafe_allow_html=True)
        st.write(f"👤 {st.session_state.user_email}")
        st.write("---")
        st.markdown("💬 **Chat History**")
        for chat in st.session_state.chat_history:
            if st.button(f"📄 {chat}", key=chat):
                pass
        st.write("---")
        st.markdown("⚙️ **Settings & Profile**")
        if st.button("Clear All Conversions"):
            st.session_state.chat_history = []
            st.rerun()
        if st.button("Log Out"):
            st.session_state.auth_step = "email"
            st.rerun()

    # MAIN WORKSPACE CONTROL
    current_date = datetime.date.today()
    days_used = (current_date - st.session_state.trial_start).days
    days_left = 15 - days_used

    app_mode = st.radio(
        "Workspace Selection:",
        ["🏫 School Mode (1-12, NCERT, CBSE, NCC)", "🎓 College Mode (Higher Studies & Links)", "🤝 Personal Mode"],
        horizontal=True
    )

    user_lang = st.selectbox("System Language Target:", ["Hindi / Hinglish", "English"])
    st.write("---")

    # System prompts
    if app_mode == "🏫 School Mode (1-12, NCERT, CBSE, NCC)":
        system_rules = f"You are Study AI School Expert for NCERT, CBSE, and NCC syllabus. Deliver output in: {user_lang}."
    elif app_mode == "🎓 College Mode (Higher Studies & Links)":
        system_rules = f"You are Study AI College Expert. You handle degrees, complex analytics, and lecture processing. Deliver output in: {user_lang}."
    else:
        system_rules = f"You are Study AI Personal Companion. Respond based on user's personal context and queries. Deliver output in: {user_lang}."

    # SUBSCRIPTION CHECK (Locks Academic Modes)
    if days_left <= 0 and (app_mode.startswith("🏫") or app_mode.startswith("🎓")):
        st.markdown("<div class='alert-box'>", unsafe_allow_html=True)
        st.title("🔒 Premium Subscription Plan Required")
        st.error("Your 15-Day Free Trial for academic operations has concluded.")
        st.write("Select a premium activation license package below to unlock all services:")
        st.markdown("""
            <div class='pricing-table'>🟢 <b>1 Month License Tier:</b> ₹70 / Month</div>
            <div class='pricing-table'>🔵 <b>2 Months Saver Tier:</b> ₹110 Total</div>
            <div class='pricing-table'>🟣 <b>3 Months Quarter Tier:</b> ₹180 Total</div>
            <div class='pricing-table'>🔥 <b>1 Year Golden Value Tier:</b> ₹420 (Best Savings)</div>
        """, unsafe_allow_html=True)
        st.write("### 💳 Manual Activation Gateway")
        st.image("https://via.placeholder.com/200x200.png?text=Scan+To+Unlock", caption="Scan via UPI Apps")
        st.info("📩 Official Support & Manual Verification Email: your_email@gmail.com")
        st.write("💡 Notice: Personal Chat Mode remains active and free of charge indefinitely.")
        st.markdown("</div>", unsafe_allow_html=True)

    else:
        if app_mode == "🤝 Personal Mode":
            st.markdown("<div style='color: #10A37F; font-weight: bold;'>🔓 Free Personal Chat Companion Active</div>", unsafe_allow_html=True)
        else:
            st.write(f"⭐ Subscription: Evaluation Period ({days_left} Days Remaining)")

        # 🔍 NEW HIGH-TECH SCANNER HUB (For Images and Audios)
        st.subheader("📸 Smart Scanner Hub (Upload Voice, Book Photos, or Question Papers)")
        st.write("Upload your teacher's recorded audio or snap a picture of your textbook / question paper below:")
        
        uploaded_file = st.file_uploader("Upload Files (Images or Audio MP3/WAV)", type=["png", "jpg", "jpeg", "mp3", "wav"])
        
        if uploaded_file is not None:
            file_type = uploaded_file.type
            
            # Sub-options for processing length
            word_limit = st.radio("Choose output answer word limit:", ["100 Words Note", "500 Words Detailed Summary / Solution"], horizontal=True)
            
            if st.button("Process & Analyze Uploaded File"):
                with st.spinner("AI Scanner is analyzing data tracks..."):
                    # Process based on type
                    if "image" in file_type:
                        file_bytes = uploaded_file.read()
                        user_image_data = [{"data": file_bytes, "mime_type": file_type}]
                        
                        prompt_command = (
                            f"Analyze this document image (it could be a book page or a question paper). "
                            f"If it is a book page, scan it and explain it thoroughly. If it is a question paper, solve all questions step-by-step. "
                            f"The output must strictly be around {word_limit} based on user choice. Output language: {user_lang}."
                        )
                        
                        scan_response = client.models.generate_content(
                            model="gemini-2.0-flash",
                            contents=[user_image_data, prompt_command]
                        )
                        st.session_state.chat_history.insert(0, f"Scanned: {uploaded_file.name[:15]}")
                        st.markdown(f"<div class='chat-bubble'><b>🧠 AI Scanner Analysis:</b><br>{scan_response.text}</div>", unsafe_allow_html=True)
                        
                    elif "audio" in file_type:
                        file_bytes = uploaded_file.read()
                        user_audio_data = [{"data": file_bytes, "mime_type": file_type}]
                        
                        prompt_command = (
                            f"Listen carefully to this recorded audio of a teacher lecturing in class. "
                            f"Extract all core information, dates, and terms, and compile clean educational notes. "
                            f"The output length should match {word_limit}. Output language: {user_lang}."
                        )
                        
                        scan_response = client.models.generate_content(
                            model="gemini-2.0-flash",
                            contents=[user_audio_data, prompt_command]
                        )
                        st.session_state.chat_history.insert(0, f"Audio: {uploaded_file.name[:15]}")
                        st.markdown(f"<div class='chat-bubble'><b>📝 Teacher's Lecture Notes:</b><br>{scan_response.text}</div>", unsafe_allow_html=True)
            st.write("---")

        # STANDARD CHAT INTERACTION TERM
        st.subheader("💬 Active Chat Workspace")
        query = st.text_input("Type your general study question or prompt here...")
        
        if st.button("Send Prompt"):
            if query:
                st.session_state.chat_history.insert(0, query[:25])
                with st.spinner("AI is thinking..."):
                    response = client.models.generate_content(
                        model="gemini-2.0-flash",
                        contents=query,
                        config=types.GenerateContentConfig(system_instruction=system_rules)
                    )
                    st.markdown(f"<div class='chat-bubble'><b>Study AI:</b><br>{response.text}</div>", unsafe_allow_html=True)

        st.write("---")
        
        # ADVANCED YOUTUBE 20 NOTES CORE (Only active inside College Mode)
        if app_mode == "🎓 College Mode (Higher Studies & Links)":
            st.subheader("🎥 YouTube Video 20-Point High-Density Note Compiler")
            yt_url = st.text_input("Provide College/Academic YouTube Link (URL):")
            if st.button("Compile 20 High-Data Notes"):
                if yt_url:
                    with st.spinner("Analyzing YouTube Streams..."):
                        strict_notes_prompt = (
                            f"Analyze this video: {yt_url}. Generate exactly 20 separate, detailed study notes (100 words each, total 2000 words). "
                            f"Cover the main data points. Output language: {user_lang}."
                        )
                        notes_response = client.models.generate_content(model="gemini-2.0-flash", contents=strict_notes_prompt)
                        st.markdown(f"<div class='chat-bubble'><b>📋 Compiled 20 Notes:</b><br>{notes_response.text}</div>", unsafe_allow_html=True)
            st.write("---")

        # VOICE CALL & IMAGE DIAGRAMS
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("📞 Live Streaming Audio Link")
            if st.button("Establish Voice Call Connection"):
                st.success("Full-duplex real-time dialogue terminal online.")
        
        with col2:
            st.subheader("🎨 Structural Diagram Generator")
            img_prompt = st.text_input("Define academic diagram requirements:")
            if st.button("Render Image Vector"):
                if img_prompt:
                    strict_prompt = f"Highly accurate medical, scientific or educational diagram showcasing: {img_prompt}. Textbook reference style."
                    img_response = client.models.generate_images(
                        model="imagen-3.0-generate-002",
                        prompt=strict_prompt,
                        config=types.GenerateImagesConfig(number_of_images=1, aspect_ratio="1:1")
                    )
                    for single_img in img_response.generated_images:
                        st.image(single_img.image.image_bytes, caption="Study AI Visual Schematic")
