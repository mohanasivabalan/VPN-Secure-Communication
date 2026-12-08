import streamlit as st
import socket
from cryptography.fernet import Fernet
import time
import os

st.set_page_config(page_title="VPN Chat", layout="centered")

st.title("🔐 VPN Secure Communication System")

# ===== FIXED KEY (same as server) =====
cipher = Fernet(b'viB-Sey7iwSNs0KCdcSEV8NoRXL15ynBU26BYttVrdI=')

# ===== SESSION STATE =====
if "connected" not in st.session_state:
    st.session_state.connected = False

# ===== LOGIN =====
st.subheader("🔑 Login")

username = st.text_input("Username")
password = st.text_input("Password", type="password")

if st.button("Connect"):
    try:
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.connect(("127.0.0.1", 9999))

        # send login
        client.send(f"{username},{password}".encode())
        response = client.recv(1024).decode()

        if response == "SUCCESS":
            st.success("✅ Connected successfully!")
            st.session_state.client = client
            st.session_state.username = username
            st.session_state.connected = True
        else:
            st.error("❌ Login failed!")

    except Exception as e:
        st.error(f"❌ Connection failed: {e}")

# ===== CHAT SECTION =====
if st.session_state.connected:
    st.subheader("💬 Live Chat")

    # ===== SHOW MESSAGES =====
    if os.path.exists("messages.txt"):
        with open("messages.txt", "rb") as f:
            messages = f.readlines()

        st.markdown("### 📨 Messages")

        for msg in messages[-10:]:
            try:
                text = msg.decode().strip()

                if text.startswith(st.session_state.username):
                    st.markdown(
                        f"<div style='background-color:#DCF8C6;padding:10px;border-radius:10px;margin:5px;text-align:right;'>"
                        f"<b>You:</b> {text.split(':',1)[1]}"
                        f"</div>",
                        unsafe_allow_html=True
                    )
                else:
                    st.markdown(
                        f"<div style='background-color:#EAEAEA;padding:10px;border-radius:10px;margin:5px;'>"
                        f"<b>{text}</b>"
                        f"</div>",
                        unsafe_allow_html=True
                    )
            except:
                st.markdown("📁 File received")

    # ===== SEND MESSAGE =====
    st.markdown("### ✏️ Send Message")
    msg = st.text_input("Type your message")

    if st.button("Send Message"):
        if msg:
            try:
                text = f"{st.session_state.username}: {msg}"
                encrypted = cipher.encrypt(text.encode())
                st.session_state.client.send(encrypted)
                st.success("Message sent!")
            except:
                st.error("Send failed!")

    # ===== FILE TRANSFER =====
    st.markdown("### 📁 Send File")

    file = st.file_uploader("Upload file")

    if file is not None:
        try:
            data = file.read()
            encrypted = cipher.encrypt(data)
            st.session_state.client.send(encrypted)
            st.success("File sent securely!")
        except:
            st.error("File send failed!")

    # ===== AUTO REFRESH =====
    time.sleep(2)
    st.rerun()