import socket
import threading
from cryptography.fernet import Fernet

# ===== FIXED KEY (IMPORTANT) =====
key = b'viB-Sey7iwSNs0KCdcSEV8NoRXL15ynBU26BYttVrdI='
cipher = Fernet(key)

print("🔑 Using Fixed Key:", key.decode())

HOST = "127.0.0.1"
PORT = 9999

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen(5)

print("🚀 Server running on port 9999...")

# ===== USERS =====
USERS = {
    "admin": "1234",
    "user": "pass"
}

def handle_client(conn, addr):
    print("🔌 Connected:", addr)

    try:
        # LOGIN
        login_data = conn.recv(1024).decode()
        print("📥 Received:", login_data)

        if "," not in login_data:
            conn.send("FAIL".encode())
            conn.close()
            return

        username, password = login_data.split(",", 1)

        if username in USERS and USERS[username] == password:
            conn.send("SUCCESS".encode())
            print("✅ Login success:", username)
        else:
            conn.send("FAIL".encode())
            print("❌ Login failed:", username)
            conn.close()
            return

        # CHAT LOOP
        while True:
            data = conn.recv(4096)
            if not data:
                break

            try:
                decrypted = cipher.decrypt(data)

                with open("messages.txt", "ab") as f:
                    f.write(decrypted + b"\n")

                print("💬 Message saved")

            except Exception as e:
                print("❌ Decryption error:", e)

    except Exception as e:
        print("❌ Error:", e)

    finally:
        print("🔌 Disconnected:", addr)
        conn.close()

# MAIN LOOP
while True:
    conn, addr = server.accept()
    threading.Thread(target=handle_client, args=(conn, addr)).start()