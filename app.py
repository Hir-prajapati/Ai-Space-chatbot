import streamlit as st
import google.generativeai as genai
import requests
import os
from datetime import datetime
from dotenv import load_dotenv
import auth  # user authentication helper

# ------------------------------
# Load environment variables
# ------------------------------
load_dotenv()
NASA_API_KEY = os.getenv("NASA_API_KEY", "DEMO_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Configure Gemini API
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

# Initialize database
auth.init_db()

# ------------------------------
# NASA Missions Database
# ------------------------------
NASA_MISSIONS = {
    "apollo": {
        "name": "Apollo Program",
        "years": "1961-1972",
        "description": "The Apollo program was designed to land humans on the Moon and bring them safely back to Earth. Six of the missions achieved this goal. Apollo 11 was the first to land on July 20, 1969.",
        "key_achievements": "First humans on the Moon, scientific research, lunar samples"
    },
    "artemis": {
        "name": "Artemis Program",
        "years": "2017-Present",
        "description": "NASA's program to return humans to the Moon by 2025. First woman and first person of color on the Moon.",
        "key_achievements": "Orion spacecraft, Gateway lunar station, sustainable lunar exploration"
    },
    "iss": {
        "name": "International Space Station",
        "years": "1998-Present",
        "description": "The ISS is a modular space station in low Earth orbit. Multinational collaborative project.",
        "key_achievements": "Continuous human presence in space since 2000, scientific research in microgravity"
    },
    "hubble": {
        "name": "Hubble Space Telescope",
        "years": "1990-Present",
        "description": "Hubble has revolutionized astronomy with deep views of the universe.",
        "key_achievements": "Deep field images, dark energy research, exoplanet atmospheres"
    },
    "james webb": {
        "name": "James Webb Space Telescope",
        "years": "2021-Present",
        "description": "JWST studies cosmic history—from the Big Bang to galaxy formation.",
        "key_achievements": "First images of early universe, exoplanet characterization"
    },
    "mars rover": {
        "name": "Mars Rover Program",
        "years": "1997-Present",
        "description": "Robotic vehicles exploring Mars: Sojourner, Spirit, Opportunity, Curiosity, Perseverance.",
        "key_achievements": "Evidence of past water, organic compounds, preparation for human exploration"
    },
    "voyager": {
        "name": "Voyager Program",
        "years": "1977-Present",
        "description": "Two robotic probes studying outer Solar System and beyond.",
        "key_achievements": "First images of Jupiter, Saturn, Uranus, Neptune; interstellar mission"
    }
}

# ------------------------------
# Helper Functions
# ------------------------------
def get_apod():
    """Fetch Astronomy Picture of the Day from NASA API"""
    try:
        url = f"https://api.nasa.gov/planetary/apod?api_key={NASA_API_KEY}"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        return {
            "title": data.get("title", "Astronomy Picture of the Day"),
            "explanation": data.get("explanation", ""),
            "url": data.get("url", ""),
            "date": data.get("date", "")
        }
    except Exception as e:
        st.error(f"Error fetching APOD: {e}")
        return None


def get_mission_info(mission_query):
    mission_query = mission_query.lower()
    for key, info in NASA_MISSIONS.items():
        if key in mission_query:
            return info
    return None


def chat_with_gemini(prompt):
    if not GEMINI_API_KEY:
        return "Gemini API key not configured. Please set GEMINI_API_KEY."
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error: {str(e)}"


def get_bot_answer(query):
    query_lower = query.lower()
    # APOD
    if "apod" in query_lower or "astronomy picture" in query_lower:
        apod_data = get_apod()
        if apod_data:
            return f"**Today's Astronomy Picture of the Day:** {apod_data['title']}\n\n{apod_data['explanation']}\n\nImage URL: {apod_data['url']}"
        return "Sorry, could not fetch APOD right now."
    
    # NASA mission info
    mission_info = get_mission_info(query)
    if mission_info:
        return f"**{mission_info['name']}** ({mission_info['years']})\n\n{mission_info['description']}\n\n**Key Achievements:** {mission_info['key_achievements']}"
    
    # Greeting
    if any(greet in query_lower for greet in ["hello", "hi", "hey", "greetings"]):
        return "Hello! I'm NASA Space Chatbot 🚀. Ask me about NASA missions, space science, or APOD!"
    
    # Fallback to Gemini
    return chat_with_gemini(f"You are a NASA expert assistant. Answer this question: {query}")


# ------------------------------
# Streamlit Setup
# ------------------------------
st.set_page_config(page_title="NASA Space Chatbot", page_icon="🚀", layout="wide")

# ------------------------------
# Custom CSS (Updated with Full-Width Navigation Buttons)
# ------------------------------
st.markdown("""
<style>
/* Existing Header Styles */
.header-container {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 1rem 2rem;
    border-radius: 1rem;
    background: linear-gradient(90deg, #0f3057, #00587a);
    color: white;
    box-shadow: 0 8px 20px rgba(0,0,0,0.25);
    margin-bottom: 1.5rem;
}
.header-left {
    display: flex;
    align-items: center;
}
.header-left img {
    width: 80px;
    height: 80px;
    margin-right: 1rem;
    border-radius: 50%;
    border: 2px solid white;
    object-fit: cover;
}
.header-left .title-container h1 {
    margin: 0;
    font-size: 2rem;
    font-weight: 700;
}
.header-left .title-container p {
    margin: 0;
    font-size: 1rem;
    color: #d0e1f9;
}
.header-right {
    font-size: 0.9rem;
    color: #cfe0f5;
}
.chat-message {
    padding: 1rem;
    border-radius: 1rem;
    margin-bottom: 1rem;
    max-width: 70%;
    box-shadow: 0 3px 6px rgba(0,0,0,0.1);
    font-size: 1rem;
    line-height: 1.5;
}
.chat-message.user {
    background-color: #0077b6;
    color: white;
    margin-left: 25%;
}
.chat-message.assistant {
    background-color: #e0f7fa;
    color: #03045e;
    margin-right: 25%;
}
.chat-message .timestamp {
    font-size: 0.65rem;
    opacity: 0.6;
    text-align: right;
    margin-top: 0.5rem;
}

/* New Sidebar Navigation Styles */
.sidebar .sidebar-content {
    background: linear-gradient(180deg, #0f3057 0%, #00587a 100%);
    padding: 1rem;
}

.stRadio > div > label {
    display: flex !important;
    align-items: center;
    justify-content: flex-start;
    padding: 0.75rem 1rem;
    margin: 0.25rem 0;
    border-radius: 0.75rem;
    background: linear-gradient(135deg, rgba(15, 48, 87, 0.8) 0%, rgba(0, 88, 122, 0.8) 100%);
    color: white;
    font-weight: 500;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    transition: all 0.3s ease;
    border: 1px solid rgba(255, 255, 255, 0.1);
    cursor: pointer;
    position: relative;
    overflow: hidden;
    width: 100% !important;  /* Full width within sidebar */
    box-sizing: border-box;
}

.stRadio > div > label:hover {
    background: linear-gradient(135deg, rgba(0, 88, 122, 0.9) 0%, rgba(15, 48, 87, 0.9) 100%);
    transform: translateX(5px);
    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.2);
    color: #ffffff;
}

.stRadio > div > label[aria-checked="true"] {
    background: linear-gradient(135deg, #0077b6 0%, #00587a 100%);
    font-weight: 700;
    box-shadow: 0 6px 16px rgba(0, 119, 182, 0.3);
    transform: scale(1.02);
}

.stRadio > div > label[aria-checked="true"] .icon {
    color: #ffffff;
    filter: brightness(1.2);
}

.stRadio > div > label .icon {
    margin-right: 0.75rem;
    font-size: 1.2rem;
    transition: color 0.3s ease;
    color: #d0e1f9;
}

.stRadio > div > label:hover .icon {
    color: #ffffff;
}

/* Sidebar Header */
.sidebar-header {
    text-align: center;
    padding: 1rem;
    background: rgba(0, 0, 0, 0.1);
    border-radius: 0.5rem;
    margin-bottom: 1.5rem;
    color: white;
    font-size: 1.1rem;
    font-weight: 600;
}

/* Smooth transitions for sidebar */
.sidebar {
    transition: all 0.3s ease;
}

/* Ensure radio container takes full width */
.stRadio > div {
    width: 100%;
}
</style>
""", unsafe_allow_html=True)

# ------------------------------
# Header
# ------------------------------
st.markdown(f"""
<div class="header-container">
    <div class="header-left">
        <img src="https://upload.wikimedia.org/wikipedia/commons/thumb/e/e5/NASA_logo.svg/1200px-NASA_logo.svg.png">
        <div class="title-container">
            <h1>🚀 NASA Space Chatbot</h1>
            <p>Professional assistant for NASA & space exploration</p>
        </div>
    </div>
    <div class="header-right">
        🌌 {"Welcome, **" + st.session_state['user']['username'] + "**" if 'user' in st.session_state and st.session_state['user'] else "Explore NASA missions & APOD"}
    </div>
</div>
""", unsafe_allow_html=True)

# ------------------------------
# Session State
# ------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []
if "user" not in st.session_state:
    st.session_state.user = None
if "page" not in st.session_state:
    st.session_state.page = "Chat"

# ------------------------------
# Helper: Require login
# ------------------------------
def require_login():
    """Redirect user to Register/Login if not logged in."""
    if not st.session_state.get("user"):
        st.warning("🚫 You must be logged in to chat.")
        st.info("Please **Register** first, then **Login** to continue.")
        st.session_state.page = "Register"
        st.stop()

# ------------------------------
# Sidebar Navigation (Updated with Icons and Custom Styling)
# ------------------------------
with st.sidebar:
    st.markdown('<div class="sidebar-header">Navigation</div>', unsafe_allow_html=True)
    
    # Define pages with icons
    pages = {
        "Chat": "💬",
        "Register": "📝",
        "Login": "🔐",
        "Profile": "👤",
        "About": "ℹ️"
    }
    
    # Custom radio with icons
    options = list(pages.keys())
    selected_index = options.index(st.session_state.page)
    
    # Use st.radio with format_func to add icons
    def format_func(option):
        return f"{pages[option]} {option}"
    
    choice = st.radio(
        "Go to",
        options=options,
        index=selected_index,
        format_func=format_func,
        key="nav_radio"
    )
    
    st.session_state.page = choice
    page = st.session_state.page

# ------------------------------
# Pages
# ------------------------------
if page == "Register":
    st.subheader("Create an Account")
    with st.form("register_form"):
        username = st.text_input("Username")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        confirm = st.text_input("Confirm Password", type="password")
        full_name = st.text_input("Full name (optional)")
        bio = st.text_area("Short bio (optional)")
        avatar = st.file_uploader("Profile picture (optional)", type=["png","jpg","jpeg"])
        submitted = st.form_submit_button("Register")
        if submitted:
            if not username or not email or not password:
                st.error("Please fill username, email, and password.")
            elif password != confirm:
                st.error("Passwords do not match.")
            else:
                avatar_bytes = avatar.getvalue() if avatar else None
                avatar_filename = avatar.name if avatar else None
                ok, msg = auth.register_user(username.strip(), email.strip(), password, full_name.strip() or None, bio.strip() or None, avatar_bytes, avatar_filename)
                if ok:
                    st.success(msg + " Please log in to continue.")
                    st.session_state.page = "Login"
                    st.experimental_rerun()
                # else:
                    # st.error(msg)

elif page == "Login":
    st.subheader("Login to Your Account")
    with st.form("login_form"):
        user_or_email = st.text_input("Username or Email")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login")
        if submitted:
            ok, payload = auth.authenticate_user(user_or_email.strip(), password)
            if ok:
                st.session_state.user = payload
                st.success(f"Welcome back, {payload.get('full_name') or payload['username']}!")
                st.session_state.page = "Chat"
                st.experimental_rerun()
            # else:
            #     st.error(payload)

elif page == "Profile":
    st.subheader("Your Profile")
    if not st.session_state.user:
        st.info("Please log in to see your profile.")
    else:
        username = st.session_state.user["username"]
        user = auth.get_user(username)
        if not user:
            st.error("User  not found.")
        else:
            col1, col2 = st.columns([1,3])
            with col1:
                if user["avatar_path"] and os.path.exists(user["avatar_path"]):
                    st.image(user["avatar_path"], width=160)
                else:
                    st.image("https://upload.wikimedia.org/wikipedia/commons/8/89/Portrait_Placeholder.png", width=160)
                st.write("**Username:**", user["username"])
                st.write("**Email:**", user["email"])
                st.write("**Member since:**", user["created_at"][:10])
                if st.button("Logout"):
                    st.session_state.user = None
                    st.success("Logged out.")
                    st.experimental_rerun()

            with col2:
                st.write("**Full Name**")
                new_name = st.text_input("Full name", value=user.get("full_name") or "")
                st.write("**Bio**")
                new_bio = st.text_area("Bio", value=user.get("bio") or "")
                avatar = st.file_uploader("Change avatar", type=["png","jpg","jpeg"])
                if st.button("Save changes"):
                    avatar_bytes = avatar.getvalue() if avatar else None
                    avatar_filename = avatar.name if avatar else None
                    ok, msg = auth.update_profile(username, full_name=new_name.strip() or None, bio=new_bio.strip() or None, avatar_bytes=avatar_bytes, avatar_filename=avatar_filename)
                    if ok:
                        st.success(msg)
                        st.session_state.user = auth.get_user(username)
                        st.experimental_rerun()
                    else:
                        st.error(msg)

elif page == "About":
    st.header("About NASA Space Chatbot 🚀")
    
    st.markdown("""
    **Purpose of this Website:**  
    The NASA Space Chatbot is designed to make space exploration and astronomy **accessible, interactive, and fun** for everyone. Whether you are a student, teacher, space enthusiast, or just curious about the universe, this platform provides reliable information about NASA missions, telescopes, space programs, and daily astronomical events.

    **How This Website is Useful:**  
    - **Learn About NASA Missions:** Explore historic and current missions such as Apollo, Artemis, Hubble, James Webb, Mars Rovers, Voyager, and the ISS. Understand their objectives, achievements, and impact on science.  
    - **Get Daily Space Inspiration:** Access NASA’s Astronomy Picture of the Day (APOD) with detailed explanations about the cosmos.  
    - **Interactive Q&A:** Ask questions about space, astronomy, and NASA programs. The AI-powered Gemini chatbot provides informative, accurate, and easy-to-understand answers.  
    - **Track Your Space Journey:** With user accounts, you can save your chat history, update your profile, and keep your exploration organized.  

    **Who Can Benefit:**  
    - **Students & Educators:** For learning about space missions, astronomy, and science projects.  
    - **Space Enthusiasts:** For staying updated with NASA news, discoveries, and cosmic phenomena.  
    - **Curious Minds:** Anyone who wants to explore the universe in an interactive and engaging way.  

    **Why Use This Website:**  
    - Access verified NASA data through official APIs.  
    - Interact with an intelligent assistant capable of explaining complex space concepts in simple language.  
    - Explore and discover space information without needing to navigate multiple websites.  
    - Learn at your own pace, anytime, anywhere, with a responsive, user-friendly interface.  

    In short, this website brings the wonders of the universe to your fingertips and makes learning about space exciting and easy! 🌌
    """)


elif page == "Chat":
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(
                f"<div class='chat-message {message['role']}'>{message['content']}<div class='timestamp'>{message['timestamp']}</div></div>",
                unsafe_allow_html=True,
            )

    # ✅ Require login before chatting
    require_login()

    # Chat input
    if prompt := st.chat_input("Ask a question about NASA or space..."):
        timestamp = datetime.now().strftime("%H:%M:%S")
        st.session_state.messages.append({"role": "user", "content": prompt, "timestamp": timestamp})
        
        with st.chat_message("user"):
            st.markdown(f"<div class='chat-message user'>{prompt}<div class='timestamp'>{timestamp}</div></div>", unsafe_allow_html=True)
        
        with st.spinner("Thinking..."):
            response = get_bot_answer(prompt)
        
        timestamp = datetime.now().strftime("%H:%M:%S")
        st.session_state.messages.append({"role": "assistant", "content": response, "timestamp": timestamp})
        
        with st.chat_message("assistant"):
            st.markdown(f"<div class='chat-message assistant'>{response}<div class='timestamp'>{timestamp}</div></div>", unsafe_allow_html=True)

    if st.button("Clear Chat", type="secondary"):
        st.session_state.messages = []
        st.stop()  # stops execution and refreshes the page                                                          