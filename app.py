import os
import time
import datetime as dt
import streamlit as st
from openai import OpenAI
import dotenv

# ------------------------------
# 1. UI set-up
# ------------------------------
st.set_page_config(page_title="Auto Threader", page_icon="🧵")
st.title("🧵 Auto thread poster")
st.markdown("Runs every **15 minutes** and posts a new message with gpt-4o-mini.")

# ------------------------------
# 2. API key from user
# ------------------------------
api_key = st.text_input("Paste your OpenAI API key:", type="password")
if not api_key:
    st.stop()

os.environ["OPENAI_API_KEY"] = api_key
client = OpenAI()

# ------------------------------
# 3. Choose where to post
# ------------------------------
platform = st.selectbox("Where should the bot post?", ["Discord", "Twitter (placeholder)"])
webhook_url = st.text_input("Discord webhook URL (leave empty to skip posting):")

# ------------------------------
# 4. Helper: generate text
# ------------------------------
def generate_thread():
    prompt = (
        "Write a concise, interesting thread post (max 2 short paragraphs) "
        "about a random curious fact or tip. Keep it under 280 characters."
    )
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=90,
        temperature=0.7,
    )
    return response.choices[0].message.content.strip()

# ------------------------------
# 5. Helper: post to Discord
# ------------------------------
def post_discord(message: str, url: str):
    import requests
    payload = {"content": message}
    requests.post(url, json=payload, timeout=10)

# ------------------------------
# 6. Scheduler loop
# ------------------------------
placeholder = st.empty()

if st.button("Start posting loop"):
    st.info("Loop started! Logs appear below.")
    last_run = None
    while True:
        now = dt.datetime.utcnow()
        # fire at 0, 15, 30, 45 minutes
        if last_run is None or (now - last_run).total_seconds() >= 900:
            last_run = now
            text = generate_thread()
            placeholder.write(f"{now.strftime('%H:%M')} - Generated: {text}")
            if platform == "Discord" and webhook_url:
                try:
                    post_discord(text, webhook_url)
                    placeholder.write("✅ Posted to Discord.")
                except Exception as e:
                    placeholder.error(f"Discord error: {e}")
            else:
                placeholder.write("⚠️  Posted to console only (no webhook).")
        time.sleep(30)  # keep CPU low