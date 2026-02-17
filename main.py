mport os
import json
import qrcode
import random
import logging
from flask import Flask, request
from telegram import Bot, Update
from telegram.ext import Dispatcher, CommandHandler, MessageHandler, Filters
import openai
from langdetect import detect

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(_name_)

# Get environment variables
BOT_TOKEN = os.environ.get("BOT_TOKEN")
OPENAI_KEY = os.environ.get("OPENAI_KEY")
UPI_ID = "7078973240@ybl"  # Your UPI ID

if not BOT_TOKEN or not OPENAI_KEY:
    raise ValueError("BOT_TOKEN and OPENAI_KEY must be set in environment variables")

# Initialize bot and Flask
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(bot, None, workers=4)
app = Flask(_name_)

# Load users.json
USER_DATA_FILE = "users.json"
if os.path.exists(USER_DATA_FILE) and os.path.getsize(USER_DATA_FILE) > 0:
    with open(USER_DATA_FILE, "r") as f:
        try:
            user_pending_payment = json.load(f)
        except json.JSONDecodeError:
            user_pending_payment = {}
else:
    user_pending_payment = {}

# Configure OpenAI
openai.api_key = OPENAI_KEY

def save_users():
    """Save user data to JSON file"""
    try:
        with open(USER_DATA_FILE, "w") as f:
            json.dump(user_pending_payment, f, indent=2)
    except Exception as e:
        logger.error(f"Error saving users: {e}")

def get_greeting(name, text):
    """Get personalized greeting based on user's message"""
    t = text.lower()
    if any(w in t for w in ["salam", "assalamualaikum", "walekum"]):
        return f"Assalamualaikum {name} bhai 🌙"
    if any(w in t for w in ["namaste", "pranam", "ram ram"]):
        return f"Namaste {name} ji 🙏"
    if any(w in t for w in ["sat sri akal", "waheguru"]):
        return f"Sat Sri Akal {name} veere 🙏"
    if any(w in t for w in ["jesus", "christ"]):
        return f"Praise the Lord {name} ✝️"
    try:
        if detect(text) == "hi":
            return f"Vanakkam {name} anna 🇮🇳"
    except:
        pass
    return f"Hello {name} bro 👋"

def legal_document(prompt):
    """Generate legal document using OpenAI"""
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a legal document expert. Create formal court/FIR documents."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1000
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Error generating legal document: {e}")
        return "❌ Sorry, legal document generation failed. Please try again."

def ai_reply(prompt):
    """Get AI response"""
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Error getting AI reply: {e}")
        return "❌ AI service temporarily unavailable."

def make_image(prompt):
    """Generate image using DALL-E"""
    try:
        response = openai.Image.create(
            prompt=prompt,
            n=1,
            size="1024x1024"
        )
        return response['data'][0]['url']
    except Exception as e:
        logger.error(f"Error generating image: {e}")
        return None

def generate_key(panel_name):
    """Generate fake license key"""
    import string
    pattern = f"{panel_name.upper()}-" + "-".join([
        ''.join(random.choices(string.ascii_uppercase + string.digits, k=4)),
        ''.join(random.choices(string.ascii_uppercase + string.digits, k=4)),
        ''.join(random.choices(string.a…