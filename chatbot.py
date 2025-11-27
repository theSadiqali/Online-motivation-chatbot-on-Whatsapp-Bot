from flask import Flask, request
import requests
import os
from dotenv import load_dotenv
import google.generativeai as genai

# ---------------------------
# LOAD ENV VARIABLES
# ---------------------------
load_dotenv()

app = Flask(__name__)

# ---------------------------
# CONFIG
# ---------------------------
VERIFY_TOKEN = "bibi_masooma_token"
WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN")  # put in .env
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")  # put in .env
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")  # put your Gemini key in .env

genai.configure(api_key=GEMINI_API_KEY)

# ---------------------------
# MODEL & CHAT SESSION
# ---------------------------
model = genai.GenerativeModel(
    "gemini-2.5-flash",
    system_instruction="""
You are BIBI MASOOMA, a caring, soft, kind motivational coach.
Always motivate the user, no matter the topic.
"""
)
chat_session = model.start_chat(history=[])

# ---------------------------
# SEND WHATSAPP MESSAGE
# ---------------------------
def send_whatsapp_message(to_number, message):
    url = f"https://graph.facebook.com/v19.0/{PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    data = {
        "messaging_product": "whatsapp",
        "to": to_number,
        "type": "text",
        "text": {"body": message}
    }
    response = requests.post(url, headers=headers, json=data)
    print("WhatsApp API Send Response:", response.text)

# ---------------------------
# GENERATE MOTIVATIONAL RESPONSE
# ---------------------------
def generate_motivation(user_text):
    response = chat_session.send_message(user_text)
    return response.text

# ---------------------------
# WEBHOOK – GET + POST
# ---------------------------
@app.route("/webhook", methods=["GET", "POST"])
def webhook():
    # GET – verification
    if request.method == "GET":
        token = request.args.get("hub.verify_token")
        challenge = request.args.get("hub.challenge")
        if token == VERIFY_TOKEN:
            print("Webhook verified!")
            return challenge
        return "Verification failed"

    # POST – incoming message
    if request.method == "POST":
        data = request.get_json()
        print("\n====== INCOMING WHATSAPP WEBHOOK ======")
        print(data)
        print("========================================\n")

        try:
            msg = data["entry"][0]["changes"][0]["value"]["messages"][0]
            sender = msg["from"]
            user_text = msg["text"]["body"]

            # Generate Gemini motivational reply
            reply = generate_motivation(user_text)
            send_whatsapp_message(sender, reply)

        except Exception as e:
            print("Error:", e)

        return "OK", 200

# ---------------------------
# RUN FLASK SERVER
# ---------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
