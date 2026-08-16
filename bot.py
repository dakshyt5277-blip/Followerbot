import telegram
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
import subprocess
import time
import threading

# --- CONFIGURATION ---
BOT_TOKEN = "8875533208:AAGalK7_Fg4qmqUqRty9PbjnVEsqK2rj13s"  # <--- REPLACE THIS WITH YOUR TOKEN
CRAFTLAND_CODE = "#FREEFIRE85E60D86E488062A6B7BCF89290ACCE6Q813" # <--- REPLACE WITH ACTUAL CODE

# Define 10 emulator ports corresponding to the Dockerfile loop
# ff_bot_0 -> 5554, ff_bot_1 -> 5556, etc.
EMULATORS = {
    0: "emulator-5554",
    1: "emulator-5556",
    2: "emulator-5558",
    3: "emulator-5560",
    4: "emulator-5562",
    5: "emulator-5564",
    6: "emulator-5566",
    7: "emulator-5568",
    8: "emulator-5570",
    9: "emulator-5572"
}

# Track who is using which emulator
# { user_id: emulator_name }
active_users = {}
available_emulators = list(EMULATORS.values())

def adb_command(cmd):
    """Helper to run ADB commands."""
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        return result.stdout
    except Exception as e:
        print(f"ADB Error: {e}")
        return ""

async def start_command(update: telegram.Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_name = update.effective_user.first_name
    
    # Check if user is already playing
    if user_id in active_users:
        await update.message.reply_text(f"🔥 {user_name}, you are already playing on {active_users[user_id]}!")
        return

    # Check if any emulators are available
    if not available_emulators:
        await update.message.reply_text("❌ All 10 Craftland slots are full!")
        return

    # Assign first available emulator
    assigned_emu = available_emulators.pop(0)
    active_users[user_id] = assigned_emu

    # 1. Clear previous game state (optional but good practice)
    adb_command(["adb", "-s", assigned_emu, "shell", "am", "start", "-n", "com.garena.game.ffkg/.LoginActivity"])
    
    # 2. Input Craftland Code
    # Wait a bit for the game to load
    time.sleep(2)
    
    # Type the code into the input field (assuming standard input focus)
    adb_command(["adb", "-s", assigned_emu, "shell", "input", "text", CRAFTLAND_CODE])
    # Press Enter to submit
    adb_command(["adb", "-s", assigned_emu, "shell", "input", "keyevent", "66"])

    await update.message.reply_text(
        f"✅ {user_name} joined Craftland!\n"
        f"📺 Emulator: {assigned_emu}\n"
        f"📡 Code: {CRAFTLAND_CODE}\n"
        f"Type /stop to leave."
    )

async def stop_command(update: telegram.Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_name = update.effective_user.first_name

    if user_id not in active_users:
        await update.message.reply_text(f"{user_name}, you are not playing.")
        return

    assigned_emu = active_users.pop(user_id)
    available_emulators.append(assigned_emu)

    # Optional: Kill the Free Fire process on that emulator to free resources
    adb_command(["adb", "-s", assigned_emu, "shell", "am", "force-stop", "com.garena.game.ffkg"])

    await update.message.reply_text(
        f"👋 {user_name} left Craftland.\n"
        f"📺 {assigned_emu} is now free."
    )

def main():
    # Use the token
    app = Application.builder().token(BOT_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("stop", stop_command))
    
    print("🤖 Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
