import streamlit as st
from groq import Groq
from streamlit_js_eval import streamlit_js_eval

# Setting up the Streamlit page configuration
st.set_page_config(page_title="Elite AI Interview Simulator", page_icon="💼")

# العنوان الفخم وحقوق التطوير
st.title("Elite AI Interview Simulator 🚀")
st.markdown(
    """
    <div style='margin-top: -15px; margin-bottom: 25px;'>
        <span style='font-size: 1.3rem; font-weight: 700; background: linear-gradient(90deg, #D4AF37, #FFDF73); -webkit-background-clip: text; -webkit-text-fill-color: transparent; text-shadow: 1px 1px 2px rgba(0,0,0,0.1);'>
            ✨ Developed by AI & Machine Learning Engineer Montaser
        </span>
    </div>
    """, 
    unsafe_allow_html=True
)

# Initialize session state variables
if "setup_complete" not in st.session_state:
    st.session_state.setup_complete = False
if "user_message_count" not in st.session_state:
    st.session_state.user_message_count = 0
if "feedback_shown" not in st.session_state:
    st.session_state.feedback_shown = False
if "chat_complete" not in st.session_state:
    st.session_state.chat_complete = False
if "messages" not in st.session_state:
    st.session_state.messages = []

def show_feedback():
    st.session_state.feedback_shown = True

# Setup stage for collecting user details
if not st.session_state.setup_complete:
    st.subheader('Personal Information')

    if "name" not in st.session_state:
        st.session_state["name"] = ""
    if "experience" not in st.session_state:
        st.session_state["experience"] = ""
    if "skills" not in st.session_state:
        st.session_state["skills"] = ""

    st.session_state["name"] = st.text_input(label="Name", value=st.session_state["name"], placeholder="Enter your name", max_chars=40)
    st.session_state["experience"] = st.text_area(label="Experience", value=st.session_state["experience"], placeholder="Describe your experience", max_chars=200)
    st.session_state["skills"] = st.text_area(label="Skills", value=st.session_state["skills"], placeholder="List your skills", max_chars=200)

    st.subheader('Company and Position')

    if "level" not in st.session_state:
        st.session_state["level"] = "Junior"
    if "position" not in st.session_state:
        st.session_state["position"] = "Data Scientist"
    if "company" not in st.session_state:
        st.session_state["company"] = "Amazon"

    col1, col2 = st.columns(2)
    with col1:
        st.session_state["level"] = st.radio(
            "Choose level",
            key="visibility",
            options=["Junior", "Mid-level", "Senior"],
            index=["Junior", "Mid-level", "Senior"].index(st.session_state["level"])
        )

    with col2:
        st.session_state["position"] = st.selectbox(
            "Choose a position",
            ("Data Scientist", "Data Engineer", "ML Engineer", "BI Analyst", "Financial Analyst"),
            index=("Data Scientist", "Data Engineer", "ML Engineer", "BI Analyst", "Financial Analyst").index(st.session_state["position"])
        )

    st.session_state["company"] = st.selectbox(
        "Select a Company",
        ("Amazon", "Meta", "Udemy", "365 Company", "Nestle", "LinkedIn", "Spotify"),
        index=("Amazon", "Meta", "Udemy", "365 Company", "Nestle", "LinkedIn", "Spotify").index(st.session_state["company"])
    )

    if st.button("Start Interview"):
        if not st.session_state["name"].strip() or not st.session_state["experience"].strip() or not st.session_state["skills"].strip():
            st.error("⚠️ Please fill out your Name, Experience, and Skills to start the interview.")
        else:
            st.session_state.setup_complete = True
            st.rerun()

# Interview phase
if st.session_state.setup_complete and not st.session_state.feedback_shown and not st.session_state.chat_complete:

    st.info("Start by introducing yourself", icon="👋")

    client = Groq(api_key=st.secrets["GROQ_API_KEY"])

    if "groq_model" not in st.session_state:
        st.session_state["groq_model"] = "llama3-70b-8192"

    if not st.session_state.messages:
        st.session_state.messages = [{
            "role": "system",
            "content": (f"You are a professional HR executive conducting a mock interview for an interviewee named {st.session_state['name']} "
                        f"with experience: {st.session_state['experience']} and skills: {st.session_state['skills']}. "
                        f"The position is {st.session_state['level']} {st.session_state['position']} "
                        f"at {st.session_state['company']}. Ask one question at a time and keep it concise.")
        }]

    # Display chat messages with custom professional avatars
    for message in st.session_state.messages:
        if message["role"] != "system":
            # تخصيص الأيقونة حسب المرسل: المستخدم يظهر بأيقونة 💻 والمساعد يظهر بأيقونة 👔
            avatar_icon = "💻" if message["role"] == "user" else "👔"
            with st.chat_message(message["role"], avatar=avatar_icon):
                st.markdown(message["content"])

    if st.session_state.user_message_count < 5:
        if prompt := st.chat_input("Your response", max_chars=1000):
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user", avatar="💻"):
                st.markdown(prompt)

            if st.session_state.user_message_count < 4:
                with st.chat_message("assistant", avatar="👔"):
                    try:
                        stream = client.chat.completions.create(
                            model=st.session_state["groq_model"],
                            messages=st.session_state.messages,
                            stream=True,
                            temperature=0.7,
                            max_tokens=1024
                        )
                        response = st.write_stream((chunk.choices[0].delta.content or "") for chunk in stream)
                        st.session_state.messages.append({"role": "assistant", "content": response})
                    except Exception as e:
                        st.error(f"API Error: {e}")

            st.session_state.user_message_count += 1

    if st.session_state.user_message_count >= 5:
        st.session_state.chat_complete = True

if st.session_state.chat_complete and not st.session_state.feedback_shown:
    if st.button("Get Feedback", on_click=show_feedback):
        st.rerun()

if st.session_state.feedback_shown:
    st.subheader("Feedback")

    conversation_history = "\n".join([f"{msg['role']}: {msg['content']}" for msg in st.session_state.messages])

    feedback_client = Groq(api_key=st.secrets["GROQ_API_KEY"])

    try:
        feedback_completion = feedback_client.chat.completions.create(
            model="llama3-70b-8192",
            messages=[
                {"role": "system", "content": "You are an evaluation tool. Provide a score from 1 to 10 and detailed feedback."},
                {"role": "user", "content": f"Evaluate this interview:\n{conversation_history}"}
            ],
            max_tokens=1024
        )
        st.write(feedback_completion.choices[0].message.content)
    except Exception as e:
        st.error(f"Error generating feedback: {e}")

    if st.button("Restart Interview", type="primary"):
        streamlit_js_eval(js_expressions="parent.window.location.reload()")