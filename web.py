import os
import streamlit as st
import pandas as pd
from main import run_agent
from db import new_client, list_assignment_rows, set_completed
from main import run_agent, build_config  
from tools import make_tools  


st.set_page_config(page_title="Academia Agent", page_icon="📚", layout="centered")

st.markdown(  # draws raw HTML/CSS onto the page
    """
    <style>
    h1 { color: #14B8A6 !important; text-align: center; }  /* teal, centered page title; !important beats Streamlit's own heading color */
    .stButton > button { border-radius: 20px; }  /* pill-shaped buttons */
    .stCaption, [data-testid="stCaptionContainer"] { text-align: center; }  /* centers the tagline under the title */
    </style>
    """,
    unsafe_allow_html=True,  # lets the raw style block through; safe because it's your own text
)
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

st.title("Academia Agent")

if "uploads_used" not in st.session_state:
    st.session_state["uploads_used"] = 0

if "client" not in st.session_state:
    st.session_state["client"] = None

if "is_guest" not in st.session_state:
    st.session_state["is_guest"] = False

if "config" not in st.session_state:
    st.session_state["config"] = None

if "user_dir" not in st.session_state:
    st.session_state["user_dir"] = None

if st.session_state["client"] is None:  # the login screen; shown only while nobody is signed in
    st.caption("Upload a syllabus and get your deadlines in seconds.")  # small muted tagline: tells a visitor what the app does
    email = st.text_input("Email", placeholder="you@school.edu")  # label without the stray colon; placeholder is the gray hint inside the empty box
    password = st.text_input("Password", type="password")  # type="password" shows dots instead of letters
    if st.button("Log in", type="primary", use_container_width=True):  # primary = filled with your teal, the main action; full width lines up with the boxes
        client = new_client()  # a fresh, not-yet-signed-in client
        try:  # attempt the login
            client.auth.sign_in_with_password({"email": email, "password": password})  # signs in with the typed credentials
        except Exception:  # wrong password, no account, no internet
            st.error("Login failed. Incorrect email or password.")  # red message box
        else:  # the login worked
            st.session_state["client"] = client  # saves the signed-in client so it survives reruns
            st.rerun()  # restarts the script so the chat shows
    if st.button("Continue as guest (Try it without an account)", type="secondary", use_container_width=True):  # secondary = plain outline, the lesser action; same full width
        client = new_client()  # a fresh client for the guest
        try:  # attempt the anonymous sign-in
            client.auth.sign_in_anonymously()  # creates a temporary guest user and signs this client in
        except Exception:  # Supabase refused or no internet
            st.error("Try again later.")  # red message box
        else:  # the guest sign-in worked
            st.session_state["client"] = client  # opens the gate
            st.session_state["is_guest"] = True  # the flag the one-syllabus limit reads
            st.rerun()  # restarts the script so the chat shows
    st.stop()  # signed-out visitors end here; the chat below stays hidden

if st.session_state["user_dir"] is None:
    user_id = st.session_state["client"].auth.get_user().user.id
    folder = os.path.join(UPLOAD_DIR, user_id)
    os.makedirs(folder, exist_ok=True)
    st.session_state["user_dir"] = folder

if st.session_state["config"] is None:
    st.session_state["config"] = build_config(make_tools(st.session_state["client"], st.session_state["user_dir"])) #moved this to under , so the folder is made first and then the toolbox.

chat_table, assignment_table = st.tabs(["Chat", "Assignments"])

with assignment_table:
    rows = list_assignment_rows(st.session_state["client"], "")
    if rows:
        table = pd.DataFrame(rows)  # NEW: turns the list of rows into a table
        edited = st.data_editor(table, disabled=["id","course", "assignment_name", "due_date"], hide_index=True, use_container_width=True)  # NEW, your turn: st.data_editor on that table; disable every column except "completed"; hide_index=True; use_container_width=True
        for i in range(len(table)):  # NEW: goes through the rows one by one; i is the row number
            if edited.loc[i,"completed"] != table.loc[i, "completed"]:  # NEW, your turn: the "completed" cell in edited differs from the one in table
                set_completed(st.session_state["client"], int(table.loc[i, "id"]), bool(edited.loc[i, "completed"])) # NEW, your turn: call set_completed with the signed-in client, this row's id as a plain int, and the new completed value as a plain bool
                st.rerun()
    else:
        st.write("No assignments found.")

if "messages" not in st.session_state :
    st.session_state.messages = []
if "last_upload" not in st.session_state : 
    st.session_state.last_upload = None

uploaded = st.sidebar.file_uploader("Upload the syllabus", type =["pdf", "docx"])

with chat_table:
    for m in st.session_state.messages:
        role = "assistant" if m["role"] == "model" else "user"
        with st.chat_message(role):
            st.write(m["parts"][0]["text"])


    prompt = st.chat_input("What may I help you with today")
    if prompt:
        if uploaded and uploaded.name != st.session_state.last_upload:
            if st.session_state["is_guest"] and st.session_state.last_upload :
                st.warning("Guests can only upload one syllabus, to make more you will need to create an account.")
                st.stop()
            path = os.path.join(st.session_state["user_dir"], os.path.basename(uploaded.name))
            with open(path, "wb") as f:
                f.write(uploaded.getbuffer())
            st.session_state.last_upload = uploaded.name

            st.session_state["uploads_used"] += 1

            prompt += f"\n(The user uploaded the syllabus at {path})"

        st.session_state.messages.append({"role": "user", "parts": [{"text":prompt }]})
        reply = run_agent(st.session_state.messages, st.session_state["config"])
        st.session_state.messages.append({"role": "model", "parts": [{"text":reply }]})
        st.rerun()


        

