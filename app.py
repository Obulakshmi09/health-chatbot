
import streamlit as st
import google.generativeai as genai

# ---------------- CONFIG ----------------
genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
model = genai.GenerativeModel("gemini-1.5-flash")

st.set_page_config(page_title="Health Chatbot", page_icon="💬", layout="centered")

# ---------------- CSS ----------------
st.markdown("""
<style>
body {
    background: url('https://img.freepik.com/free-vector/healthcare-medical-blue-background_1017-26807.jpg') no-repeat center center fixed;
    background-size: cover;
    font-family: 'Segoe UI', sans-serif;
}
.chat-container {
    max-width: 700px;
    margin: auto;
    background: rgba(255, 255, 255, 0.9);
    border-radius: 20px;
    padding: 20px;
    box-shadow: 0px 6px 20px rgba(0,0,0,0.2);
}
.user-bubble {
    background: linear-gradient(135deg, #0078ff, #00c6ff);
    color: white;
    padding: 10px 15px;
    border-radius: 20px;
    margin: 10px 0;
    text-align: right;
    font-weight: 500;
}
.bot-bubble {
    background: linear-gradient(135deg, #fdfbfb, #ebedee);
    padding: 10px 15px;
    border-radius: 20px;
    margin: 10px 0;
    text-align: left;
    font-weight: 500;
}
.title {
    text-align: center;
    font-size: 28px;
    font-weight: bold;
    margin-bottom: 20px;
    padding: 15px;
    border-radius: 12px;
    color: white;
    background: linear-gradient(90deg, #28a745, #20c997);
    box-shadow: 0px 4px 12px rgba(0,0,0,0.3);
}
ul { margin: 0; padding-left: 25px; }
li { margin-bottom: 8px; list-style-type: none; }
li::before { content: "✅ "; color: #28a745; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# ---------------- INIT ----------------
st.markdown("<div class='title'>💬 AI Health Coach Chatbot</div>", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "👋 Hi! How can I help you today? (BMI, BMR, TDEE, diet, PCOD, workout...)"}]
if "mode" not in st.session_state:
    st.session_state.mode = "chat"

# ---------------- CALCULATORS ----------------
def calculate_bmi(weight, height_cm):
    height_m = height_cm / 100
    bmi = weight / (height_m ** 2)
    if bmi < 18.5:
        status = "Underweight"
    elif 18.5 <= bmi < 24.9:
        status = "Normal weight"
    elif 25 <= bmi < 29.9:
        status = "Overweight"
    else:
        status = "Obese"
    return bmi, status

def calculate_bmr(weight, height_cm, age, gender):
    if gender.lower() == "male":
        return 10 * weight + 6.25 * height_cm - 5 * age + 5
    else:
        return 10 * weight + 6.25 * height_cm - 5 * age - 161

def calculate_tdee(bmr, activity_level):
    activity_factors = {
        "Sedentary (little/no exercise)": 1.2,
        "Lightly active (1-3 days/week)": 1.375,
        "Moderately active (3-5 days/week)": 1.55,
        "Very active (6-7 days/week)": 1.725,
        "Super active (twice/day training)": 1.9,
    }
    return bmr * activity_factors.get(activity_level, 1.2)

# ---------------- CHAT HISTORY ----------------
st.markdown("<div class='chat-container'>", unsafe_allow_html=True)
for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.markdown(f"<div class='user-bubble'>{msg['content']}</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='bot-bubble'>{msg['content']}</div>", unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)

# ---------------- CHAT INPUT ----------------
if user_input := st.chat_input("Type your question here..."):
    st.session_state.messages.append({"role": "user", "content": user_input})

    if "bmi" in user_input.lower():
        st.session_state.mode = "bmi"
    elif "bmr" in user_input.lower():
        st.session_state.mode = "bmr"
    elif "tdee" in user_input.lower():
        st.session_state.mode = "tdee"
    else:
        st.session_state.mode = "chat"
        with st.spinner("Thinking..."):
            response = model.generate_content(
                f"Answer the following health-related question in 3-4 clear bullet points. "
                f"Use '-' for each point:\n{user_input}"
            )
            reply = response.text
        formatted_reply = reply.replace("-", "<li>").replace("\n", "</li>\n")
        formatted_reply = f"<ul>{formatted_reply}</ul>"
        st.session_state.messages.append({"role": "assistant", "content": formatted_reply})

# ---------------- MODE-BASED UI ----------------
mode = st.session_state.get("mode", "chat")

if mode == "bmi":
    weight = st.number_input("Enter your weight (kg):", min_value=10, max_value=300, step=1)
    height = st.number_input("Enter your height (cm):", min_value=50, max_value=250, step=1)
    if st.button("Calculate BMI"):
        bmi, status = calculate_bmi(weight, height)
        reply = f"✅ Your BMI is **{bmi:.2f}** → {status}"
        st.session_state.messages.append({"role": "assistant", "content": reply})
        st.markdown(f"<div class='bot-bubble'>{reply}</div>", unsafe_allow_html=True)

elif mode == "bmr":
    weight = st.number_input("Enter your weight (kg):", min_value=10, max_value=300, step=1)
    height = st.number_input("Enter your height (cm):", min_value=50, max_value=250, step=1)
    age = st.number_input("Enter your age:", min_value=5, max_value=120, step=1)
    gender = st.radio("Select gender:", ["Male", "Female"])
    if st.button("Calculate BMR"):
        bmr = calculate_bmr(weight, height, age, gender)
        reply = f"🔥 Your BMR is **{bmr:.2f} kcal/day**"
        st.session_state.messages.append({"role": "assistant", "content": reply})
        st.markdown(f"<div class='bot-bubble'>{reply}</div>", unsafe_allow_html=True)

elif mode == "tdee":
    weight = st.number_input("Enter your weight (kg):", min_value=10, max_value=300, step=1)
    height = st.number_input("Enter your height (cm):", min_value=50, max_value=250, step=1)
    age = st.number_input("Enter your age:", min_value=5, max_value=120, step=1)
    gender = st.radio("Select gender:", ["Male", "Female"])
    activity = st.selectbox("Select activity level:", [
        "Sedentary (little/no exercise)",
        "Lightly active (1-3 days/week)",
        "Moderately active (3-5 days/week)",
        "Very active (6-7 days/week)",
        "Super active (twice/day training)"
    ])
    if st.button("Calculate TDEE"):
        bmr = calculate_bmr(weight, height, age, gender)
        tdee = calculate_tdee(bmr, activity)
        reply = f"⚡ Your TDEE is **{tdee:.2f} kcal/day** (based on {activity})"
        st.session_state.messages.append({"role": "assistant", "content": reply})
        st.markdown(f"<div class='bot-bubble'>{reply}</div>", unsafe_allow_html=True)
