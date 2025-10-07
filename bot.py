from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
import random
import json
import os

# --- Persistent Data Management ---

# Safe path for storing data
DATA_FILE = os.path.join(os.path.dirname(__file__), "data.json")

def load_data():
    """Load saved data from JSON file"""
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                data = json.load(f)
                return data.get("users", {}), data.get("posts", [])
        except Exception as e:
            print(f"⚠️ Error loading data: {e}")
            return {}, []
    return {}, []

def save_data():
    """Save users and posts data to JSON file"""
    try:
        with open(DATA_FILE, "w") as f:
            json.dump({"users": users, "posts": posts}, f, indent=2)
    except Exception as e:
        print(f"⚠️ Error saving data: {e}")

# Load existing data
users, posts = load_data()

# --- Bot Commands ---

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Welcome to CT Engagement Bot!\n\n"
        "📘 Commands:\n"
        "• /setx <your_twitter_username> - Register your X handle\n"
        "• /addpost <tweet_link> - Add your tweet for engagement\n"
        "• /link - Get 5 random tweets to engage\n"
        "• /done - Confirm engagement (+15 points)\n"
        "• /myinfo - Show your stats\n\n"
        "💡 You need points to access engagement links!"
    )

async def setx(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) == 0:
        await update.message.reply_text("⚠️ Use it like /setx username")
        return
    username = context.args[0]
    users[update.effective_user.id] = {
        "x": username,
        "points": users.get(update.effective_user.id, {}).get("points", 0)
    }
    save_data()
    await update.message.reply_text(f"✅ Your X handle is set to @{username}")

async def addpost(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) == 0:
        await update.message.reply_text("⚠️ Use it like /addpost <tweet_link>")
        return
    link = context.args[0]
    posts.append(link)
    save_data()
    await update.message.reply_text("✅ Tweet added for engagement!")

async def link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = users.get(update.effective_user.id)
    if not user:
        await update.message.reply_text("❌ Register first using /setx <username>")
        return
    if user["points"] < 15:
        await update.message.reply_text("🚫 You need at least 15 points to get links.\nEarn points by engaging first using /done.")
        return

    if not posts:
        await update.message.reply_text("😅 No posts available right now.")
        return

    selected = random.sample(posts, min(5, len(posts)))
    text = "\n\n".join(selected)  # added space between tweets
    await update.message.reply_text(f"🔥 Engage with these posts:\n\n{text}")

async def done(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = users.get(update.effective_user.id)
    if not user:
        await update.message.reply_text("❌ Register first using /setx <username>")
        return
    user['points'] += 15
    save_data()
    await update.message.reply_text("✅ Engagement confirmed! +15 points added.")

async def myinfo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = users.get(update.effective_user.id)
    if not user:
        await update.message.reply_text("❌ You’re not registered yet. Use /setx <username> first.")
        return
    await update.message.reply_text(f"👤 @{user['x']}\n💰 Points: {user['points']}")

# --- Run the Bot ---

TOKEN = os.getenv("BOT_TOKEN", "7700542489:AAHiK6OGppjS1sGcWOXGQMd2KnNBz8DVCZg")  # local fallback

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("setx", setx))
app.add_handler(CommandHandler("addpost", addpost))
app.add_handler(CommandHandler("link", link))
app.add_handler(CommandHandler("done", done))
app.add_handler(CommandHandler("myinfo", myinfo))

print("🤖 Bot is running with data saving enabled...")
app.run_polling()
