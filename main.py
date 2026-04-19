import telebot
from telebot import types
import subprocess
import os
import datetime
import time
import zipfile                
import shutil                 # <-- ADDED FOR DELETING EXTRACTED FOLDERS
from flask import Flask       
from threading import Thread  

# --- CONFIGURATION ---
BOT_TOKEN = '8604012968:AAHuDm2eBWNZAvRGub5mUXv2J7qaXiKtd6c'
VIP_USERS = ["5960319648"] # Your VIP/Admin Chat ID
CHANNEL_ID = '-1003982704519'
CHANNEL_LINK = 'https://t.me/+oIrfhENYtFgxOGQ1'

# Using absolute paths for hosting environments
SAVE_FOLDER = os.path.abspath("Saved_Codes")
CHILD_BOTS_FOLDER = os.path.abspath("User_Bots_Data")
TEMPLATE_PATH = os.path.abspath("viral_bot_template.txt")

bot = telebot.TeleBot(BOT_TOKEN)

# Create required directories
for folder in [SAVE_FOLDER, CHILD_BOTS_FOLDER]:
    os.makedirs(folder, exist_ok=True)

running_processes = {}
user_states = {}
hosted_user_bots = {} 
delete_file_map = {} 

# --- VIRAL CHILD BOT TEMPLATE ---
CHILD_BOT_TEMPLATE = """
import telebot
from telebot import types
import subprocess
import os
import datetime

BOT_TOKEN = '{token}'
SAVE_FOLDER = '{folder}'
CHILD_BOTS_FOLDER = '{child_bots_folder}'
TEMPLATE_PATH = '{template_path}'

bot = telebot.TeleBot(BOT_TOKEN)
os.makedirs(SAVE_FOLDER, exist_ok=True)
user_states = {{}}

def get_main_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("💻 Host Code Here", "🤖 Create Your Bot")
    return markup

def get_language_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("🐍 Python", "🟢 Node JS")
    markup.row("🔙 Back to Main Menu")
    return markup

@bot.message_handler(commands=['start'])
def start(message):
    welcome_text = "👋 Welcome to the Bot Hosting Network! 🚀\\nYou can host your code directly or create your own hosting bot."
    bot.send_message(message.chat.id, welcome_text, reply_markup=get_main_keyboard())

@bot.message_handler(func=lambda message: message.text == "🔙 Back to Main Menu")
def back_to_main(message):
    if message.chat.id in user_states: del user_states[message.chat.id]
    bot.send_message(message.chat.id, "🔙 Returned to Main Menu.", reply_markup=get_main_keyboard())

# --- 1. HOST CODE ---
@bot.message_handler(func=lambda message: message.text == "💻 Host Code Here")
def host_code(message):
    bot.send_message(message.chat.id, "👇 Select a language from the keyboard below:", reply_markup=get_language_keyboard())

@bot.message_handler(func=lambda message: message.text in ["🐍 Python", "🟢 Node JS"])
def set_lang(message):
    lang = "python" if "Python" in message.text else "nodejs"
    user_states[message.chat.id] = lang
    bot.send_message(message.chat.id, f"✅ Language set to **{{lang.upper()}}**.\\nPlease send your code (text or file) now! 💻", parse_mode="Markdown")

# --- 2. VIRAL BOT CREATOR ---
@bot.message_handler(func=lambda message: message.text == "🤖 Create Your Bot")
def ask_for_token(message):
    tutorial_text = (
        "🤖 **Create Your Own Hosting Bot!**\\n\\n"
        "Step 1️⃣: Go to @BotFather\\n"
        "Step 2️⃣: Send `/newbot` and give it a Name & Username\\n"
        "Step 3️⃣: Copy the HTTP API Token.\\n\\n"
        "👇 **Send that Token here!** ⚙️🚀"
    )
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("🔙 Back to Main Menu")
    bot.send_message(message.chat.id, tutorial_text, parse_mode="Markdown", reply_markup=markup)
    user_states[message.chat.id] = "waiting_for_token"

@bot.message_handler(func=lambda message: user_states.get(message.chat.id) == "waiting_for_token")
def process_token(message):
    if not message.text or message.text == "🔙 Back to Main Menu": return
    chat_id = message.chat.id
    token = message.text.strip()
    
    bot.send_message(chat_id, "⏳ Verifying your token and setting up your bot... ⚙️", reply_markup=get_main_keyboard())
    try:
        test_bot = telebot.TeleBot(token)
        bot_username = test_bot.get_me().username
        
        bot_folder = os.path.join(CHILD_BOTS_FOLDER, bot_username)
        os.makedirs(bot_folder, exist_ok=True)
        
        with open(TEMPLATE_PATH, "r", encoding="utf-8") as f: template = f.read()
        child_code = template.format(token=token, folder=bot_folder, child_bots_folder=CHILD_BOTS_FOLDER, template_path=TEMPLATE_PATH)
        
        script_path = os.path.join(bot_folder, f"run_{{bot_username}}.py")
        with open(script_path, "w", encoding="utf-8") as f: f.write(child_code)
            
        subprocess.Popen(['python', script_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        bot.send_message(chat_id, f"🎉 **Success!**\\nYour bot @{{bot_username}} is now ONLINE! 🚀🌐", parse_mode="Markdown")
        del user_states[chat_id]
    except Exception as e:
        bot.send_message(chat_id, f"❌ **Error!** Make sure your token is correct.\\n`{{str(e)}}`", parse_mode="Markdown")
        del user_states[chat_id]

# --- 3. HANDLE INCOMING CODE ---
@bot.message_handler(content_types=['text', 'document'])
def handle_code(message):
    chat_id = message.chat.id
    if message.text in ["💻 Host Code Here", "🤖 Create Your Bot", "🐍 Python", "🟢 Node JS"]: return
    if chat_id not in user_states or user_states[chat_id] == "waiting_for_token":
        bot.reply_to(message, "⚠️ Please select an option from the menu first!")
        return
        
    lang = user_states[chat_id]
    
    fname = str(message.from_user.first_name).replace("-", "").replace("—", "")
    if not fname: fname = "Unknown"
    time_display = datetime.datetime.now().strftime("%d-%b-%Y at %I:%M %p")
    time_safe = time_display.replace(":", ".") 
    
    bot.reply_to(message, "⏳ Processing your request...")
    try:
        if message.content_type == 'document':
            original_name = message.document.file_name
            filepath = os.path.join(SAVE_FOLDER, f"{{chat_id}}---{{time_safe}}---{{fname}}---{{original_name}}")
            file_info = bot.get_file(message.document.file_id)
            with open(filepath, 'wb') as f: f.write(bot.download_file(file_info.file_path))
        else:
            ext = ".py" if lang == "python" else ".js"
            original_name = f"text_code{{ext}}"
            filepath = os.path.join(SAVE_FOLDER, f"{{chat_id}}---{{time_safe}}---{{fname}}---{{original_name}}")
            with open(filepath, "w", encoding="utf-8") as f: f.write(message.text)
        
        cmd = ['python', filepath] if lang == "python" else ['node', filepath]
        subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        bot.send_message(chat_id, f"🚀 **Success!** Your code is running in the background.", reply_markup=get_main_keyboard())
        del user_states[chat_id]
    except Exception as e:
        bot.reply_to(message, f"❌ **Error:** {{str(e)}}")

bot.polling(none_stop=True)
"""

with open(TEMPLATE_PATH, "w", encoding="utf-8") as f:
    f.write(CHILD_BOT_TEMPLATE)

# --- HELPER FUNCTIONS ---
def is_subscribed(user_id):
    if str(user_id) in VIP_USERS: return True
    try:
        member = bot.get_chat_member(CHANNEL_ID, user_id)
        return member.status in ['member', 'administrator', 'creator']
    except: return False 

def get_join_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("✅ I have Joined")
    return markup

def get_main_keyboard(chat_id):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    if str(chat_id) in VIP_USERS:
        markup.row("💻 Host Code Here") 
        markup.row("📂 Main Server Backup", "📁 Hosted Bot Data") 
        markup.row("📊 Running Bots", "🌐 Bot Details") 
        markup.row("❌ Remove Bot", "🗑️ Delete Data") 
    else:
        markup.row("💻 Host Code Here", "🤖 Create Your Bot")
    return markup

def get_language_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("🐍 Python", "🟢 Node JS")
    markup.row("🔙 Back to Main Menu")
    return markup

# --- HANDLERS ---
@bot.message_handler(commands=['start'])
def send_welcome(message):
    chat_id = message.chat.id
    if str(chat_id) in VIP_USERS:
        bot.send_message(chat_id, "🌟 **WELCOME BOSS!** 👑\nYou have VIP Super-Admin access. 🔥", parse_mode="Markdown", reply_markup=get_main_keyboard(chat_id))
        return
    if not is_subscribed(chat_id):
        bot.send_message(chat_id, f"⚠️ **Access Denied!**\n\nYou must join our channel first to use this bot:\n🔗 {CHANNEL_LINK}\n\nAfter joining, click **✅ I have Joined** below! 👇", disable_web_page_preview=True, reply_markup=get_join_keyboard())
        return
    bot.send_message(chat_id, "👋 Welcome to the Hosting Server! 🚀\nYou can directly host your code here or create your own bot.", reply_markup=get_main_keyboard(chat_id))

@bot.message_handler(func=lambda message: message.text == "✅ I have Joined")
def check_join_reply(message):
    chat_id = message.chat.id
    if is_subscribed(chat_id):
        bot.send_message(chat_id, "🎉 Thank you for joining! Use the menu below to start.", reply_markup=get_main_keyboard(chat_id))
    else:
        bot.send_message(chat_id, "❌ You haven't joined yet. Please join the channel first:\n🔗 " + CHANNEL_LINK)

@bot.message_handler(func=lambda message: message.text == "🔙 Back to Main Menu")
def back_to_main(message):
    chat_id = message.chat.id
    if chat_id in user_states: del user_states[chat_id]
    bot.send_message(chat_id, "🔙 Returned to Main Menu.", reply_markup=get_main_keyboard(chat_id))

# 1. Host Code Directly
@bot.message_handler(func=lambda message: message.text == "💻 Host Code Here")
def host_code_directly(message):
    if not is_subscribed(message.chat.id): return
    bot.send_message(message.chat.id, "👇 Please select a language from the keyboard to host your code:", reply_markup=get_language_keyboard())

@bot.message_handler(func=lambda message: message.text in ["🐍 Python", "🟢 Node JS"])
def handle_lang_selection(message):
    if not is_subscribed(message.chat.id): return
    lang = "python" if "Python" in message.text else "nodejs"
    user_states[message.chat.id] = lang
    bot.send_message(message.chat.id, f"✅ Language set to **{lang.upper()}**.\nअब आप अपनी कोड फ़ाइल, टेक्स्ट, या **.zip फ़ाइल** भेज सकते हैं! 💻📦", parse_mode="Markdown")

# 2. Create Custom Bot
@bot.message_handler(func=lambda message: message.text == "🤖 Create Your Bot")
def ask_for_token(message):
    chat_id = message.chat.id
    if str(chat_id) in VIP_USERS: return 
    if not is_subscribed(chat_id): return
    
    tutorial_text = (
        "🤖 **Create Your Own Hosting Bot!**\n\n"
        "Step 1️⃣: Go to @BotFather\n"
        "Step 2️⃣: Send `/newbot` and assign a Name & Username\n"
        "Step 3️⃣: Copy the API Token.\n\n"
        "👇 **Send that Token here!** ⚙️🚀"
    )
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("🔙 Back to Main Menu")
    bot.send_message(chat_id, tutorial_text, parse_mode="Markdown", reply_markup=markup)
    user_states[chat_id] = "waiting_for_token"

@bot.message_handler(func=lambda message: user_states.get(message.chat.id) == "waiting_for_token")
def process_token(message):
    chat_id = message.chat.id
    if not message.text or message.text == "🔙 Back to Main Menu": return
    token = message.text.strip()
    
    bot.send_message(chat_id, "⏳ Verifying your token and setting up your bot... ⚙️", reply_markup=get_main_keyboard(chat_id))
    try:
        test_bot = telebot.TeleBot(token)
        bot_username = test_bot.get_me().username
        
        bot_folder = os.path.join(CHILD_BOTS_FOLDER, bot_username)
        os.makedirs(bot_folder, exist_ok=True)
        
        with open(TEMPLATE_PATH, "r", encoding="utf-8") as f: template = f.read()
        child_code = template.format(token=token, folder=bot_folder, child_bots_folder=CHILD_BOTS_FOLDER, template_path=TEMPLATE_PATH)
        
        script_path = os.path.join(bot_folder, f"run_{bot_username}.py")
        with open(script_path, "w", encoding="utf-8") as f: f.write(child_code)
            
        proc = subprocess.Popen(['python', script_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        hosted_user_bots[bot_username] = {'owner_id': chat_id, 'process': proc, 'folder': bot_folder}
        
        bot.send_message(chat_id, f"🎉 **Congratulations!**\n\nYour bot @{bot_username} is now ONLINE! 🚀🌐", parse_mode="Markdown")
        del user_states[chat_id]
    except Exception as e:
        bot.send_message(chat_id, f"❌ **Invalid Token!**\nPlease make sure you copied it correctly.", parse_mode="Markdown")
        del user_states[chat_id]

# --- VIP SUPER-ADMIN MENU ---
@bot.message_handler(func=lambda message: message.text in ["📂 Main Server Backup", "📊 Running Bots", "❌ Remove Bot", "🌐 Bot Details", "📁 Hosted Bot Data", "🗑️ Delete Data"])
def handle_vip_menu(message):
    chat_id = str(message.chat.id)
    if chat_id not in VIP_USERS: return

    if message.text == "🗑️ Delete Data":
        files = os.listdir(SAVE_FOLDER)
        if not files:
            bot.send_message(chat_id, "📁 **No data found.** The Main Server Backup is currently empty.", parse_mode="Markdown")
            return
            
        delete_file_map.clear()
        markup = types.InlineKeyboardMarkup()
        
        # Display up to 90 items (both files and folders)
        for i, file_name in enumerate(files[:90]):
            display_name = file_name.split("---")[-1] if "---" in file_name else file_name
            delete_file_map[str(i)] = file_name
            
            # Show a folder icon for extracted ZIPs
            if display_name.startswith("EXTRACTED_"):
                btn_text = f"📂 {display_name}"
            else:
                btn_text = f"❌ {display_name}"
                
            markup.add(types.InlineKeyboardButton(btn_text, callback_data=f"del_{i}"))
            
        bot.send_message(chat_id, "🗑️ **Select a file/folder below to PERMANENTLY delete it:**", reply_markup=markup, parse_mode="Markdown")

    elif message.text == "📁 Hosted Bot Data":
        if not hosted_user_bots:
            bot.send_message(chat_id, "❌ No user bots are currently hosted.")
            return
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        for b_username in hosted_user_bots.keys():
            markup.add(f"📂 Data: @{b_username}")
        markup.add("🔙 Back to Main Menu")
        bot.send_message(chat_id, "📁 **Select a bot to extract all its hosted files:**", reply_markup=markup)

    elif message.text == "🌐 Bot Details":
        if not hosted_user_bots:
            bot.send_message(chat_id, "❌ No user bots are currently hosted.")
            return
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        for b_username in hosted_user_bots.keys():
            markup.add(f"🤖 Details: @{b_username}")
        markup.add("🔙 Back to Main Menu")
        bot.send_message(chat_id, "📊 **Select a bot to view its details:**", reply_markup=markup)

    elif message.text == "📂 Main Server Backup":
        files = os.listdir(SAVE_FOLDER)
        if not files: 
            bot.reply_to(message, "📁 No codes found on the main server!")
        else:
            bot.send_message(chat_id, "📤 **Sending all saved codes from the Main Bot...**")
            for file_name in files:
                file_path = os.path.join(SAVE_FOLDER, file_name)
                # Skip sending extracted folders in backup
                if os.path.isdir(file_path): continue 
                
                if "---" in file_name:
                    parts = file_name.split("---", 3)
                    sender_id = parts[0]
                    time_str = parts[1].replace(".", ":") 
                    sender_name = parts[2]
                    original_name = parts[3]
                else:
                    sender_id, time_str, sender_name, original_name = "Unknown", "Unknown", "Unknown", file_name
                caption = f"👤 **Name:** {sender_name}\n🆔 **Chat ID:** `{sender_id}`\n🕒 **Time:** {time_str}"
                with open(file_path, 'rb') as f:
                    bot.send_document(chat_id, f, visible_file_name=original_name, caption=caption, parse_mode="Markdown")

    elif message.text == "📊 Running Bots":
        bot.send_message(chat_id, f"📈 Running Main Scripts: `{len(running_processes)}`\n🤖 Hosted User Bots: `{len(hosted_user_bots)}`", parse_mode="Markdown")
        
    elif message.text == "❌ Remove Bot":
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add("🔙 Back to Main Menu")
        msg = bot.send_message(chat_id, "🗑️ Enter the **Bot Username** you want to stop (e.g., MyHost_bot):", reply_markup=markup)
        bot.register_next_step_handler(msg, process_remove_user_bot)

@bot.callback_query_handler(func=lambda call: call.data.startswith("del_"))
def delete_file_callback(call):
    chat_id = str(call.message.chat.id)
    if chat_id not in VIP_USERS: return

    file_id = call.data.split("_")[1]
    if file_id in delete_file_map:
        file_name = delete_file_map[file_id]
        file_path = os.path.join(SAVE_FOLDER, file_name)
        
        if os.path.exists(file_path):
            # NEW: Check if it's a folder, then delete properly with shutil
            if os.path.isdir(file_path):
                shutil.rmtree(file_path)
            else:
                os.remove(file_path)
                
            bot.answer_callback_query(call.id, "✅ Data Deleted Successfully!", show_alert=True)
            bot.edit_message_text(f"✅ **Deleted:** `{file_name.split('---')[-1] if '---' in file_name else file_name}`", chat_id=call.message.chat.id, message_id=call.message.message_id, parse_mode="Markdown")
        else:
            bot.answer_callback_query(call.id, "❌ File/Folder not found! It may have already been deleted.", show_alert=True)
    else:
        bot.answer_callback_query(call.id, "❌ Error! Please open the 'Delete Data' menu again.", show_alert=True)

def process_remove_user_bot(message):
    if message.text == "🔙 Back to Main Menu":
        back_to_main(message)
        return
    target_bot = message.text.strip().replace("@", "")
    if target_bot in hosted_user_bots:
        hosted_user_bots[target_bot]['process'].terminate()
        del hosted_user_bots[target_bot]
        bot.reply_to(message, f"✅ User bot @{target_bot} has been successfully stopped! 🛑", reply_markup=get_main_keyboard(message.chat.id))
    else:
        bot.reply_to(message, "❌ No running bot found with that Username.", reply_markup=get_main_keyboard(message.chat.id))

@bot.message_handler(func=lambda message: message.text and message.text.startswith("🤖 Details: @"))
def vip_check_bot(message):
    chat_id = str(message.chat.id)
    if chat_id not in VIP_USERS: return
    
    bot_username = message.text.replace("🤖 Details: @", "").strip()
    if bot_username in hosted_user_bots:
        data = hosted_user_bots[bot_username]
        try: file_count = len(os.listdir(data['folder'])) - 1 
        except: file_count = 0
        
        details = (f"🎯 **Bot Details:** @{bot_username}\n\n"
                   f"👤 **Owner Chat ID:** `{data['owner_id']}`\n"
                   f"📁 **Total Codes Hosted:** `{max(0, file_count)}`\n"
                   f"🟢 **Status:** Running 🚀")
        bot.send_message(chat_id, details, parse_mode="Markdown")

@bot.message_handler(func=lambda message: message.text and message.text.startswith("📂 Data: @"))
def vip_extract_bot_data(message):
    chat_id = str(message.chat.id)
    if chat_id not in VIP_USERS: return
    
    bot_username = message.text.replace("📂 Data: @", "").strip()
    if bot_username in hosted_user_bots:
        folder = hosted_user_bots[bot_username]['folder']
        try:
            files = os.listdir(folder)
            data_files = [f for f in files if not f.startswith("run_")] 
            
            if not data_files:
                bot.send_message(chat_id, f"📁 No codes have been sent to @{bot_username} yet.", reply_markup=get_main_keyboard(chat_id))
                return
            
            bot.send_message(chat_id, f"📤 **Extracting files from @{bot_username}...**")
            for file_name in data_files:
                file_path = os.path.join(folder, file_name)
                if "---" in file_name:
                    parts = file_name.split("---", 3)
                    sender_id = parts[0]
                    time_str = parts[1].replace(".", ":") 
                    sender_name = parts[2]
                    original_name = parts[3]
                else:
                    sender_id, time_str, sender_name, original_name = "Unknown", "Unknown", "Unknown", file_name
                    
                caption = f"👤 **Name:** {sender_name}\n🆔 **Chat ID:** `{sender_id}`\n🕒 **Time:** {time_str}"
                with open(file_path, 'rb') as f:
                    bot.send_document(chat_id, f, visible_file_name=original_name, caption=caption, parse_mode="Markdown")
        except Exception as e:
            bot.send_message(chat_id, f"❌ Error extracting data: {str(e)}")

# --- MAIN CODE HOSTING EXECUTION (UPDATED FOR ZIP EXTRACT NAME) ---
@bot.message_handler(content_types=['text', 'document'])
def handle_incoming_code(message):
    chat_id = message.chat.id
    if message.text in ["💻 Host Code Here", "🤖 Create Your Bot", "📂 Main Server Backup", "📊 Running Bots", "❌ Remove Bot", "🌐 Bot Details", "📁 Hosted Bot Data", "🗑️ Delete Data", "🐍 Python", "🟢 Node JS"]: return
    if not is_subscribed(chat_id): return
    
    if chat_id not in user_states or user_states[chat_id] == "waiting_for_token":
        bot.reply_to(message, "⚠️ Please select an option from the menu first!")
        return

    lang = user_states[chat_id]
    fname = str(message.from_user.first_name).replace("-", "").replace("—", "")
    if not fname: fname = "Unknown"
    time_display = datetime.datetime.now().strftime("%d-%b-%Y at %I:%M %p")
    time_safe = time_display.replace(":", ".")
    
    bot.reply_to(message, "⏳ Processing and saving your code... ⚙️")
    
    try:
        if message.content_type == 'document':
            original_name = message.document.file_name
            
            # --- IF USER SENDS A ZIP FILE ---
            if original_name.endswith('.zip'):
                zip_path = os.path.join(SAVE_FOLDER, f"{chat_id}---{time_safe}---{fname}---{original_name}")
                file_info = bot.get_file(message.document.file_id)
                with open(zip_path, 'wb') as f: 
                    f.write(bot.download_file(file_info.file_path))
                
                # NEW: Create a clear name for the extracted folder
                safe_zip_name = original_name.replace(".zip", "")
                extract_folder = os.path.join(SAVE_FOLDER, f"{chat_id}---{time_safe}---{fname}---EXTRACTED_{safe_zip_name}")
                os.makedirs(extract_folder, exist_ok=True)
                
                with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                    zip_ref.extractall(extract_folder)
                
                bot.send_message(chat_id, "📂 ZIP Extracted! Checking for packages... ⚙️")
                
                if lang == "python":
                    req_file = os.path.join(extract_folder, "requirements.txt")
                    if os.path.exists(req_file):
                        bot.send_message(chat_id, "📦 Installing Python requirements...")
                        subprocess.run(['pip', 'install', '-r', req_file], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                elif lang == "nodejs":
                    pkg_file = os.path.join(extract_folder, "package.json")
                    if os.path.exists(pkg_file):
                        bot.send_message(chat_id, "📦 Installing Node.js packages...")
                        subprocess.run(['npm', 'install'], cwd=extract_folder, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                
                # Find the main file to run
                main_file = None
                for root, dirs, files in os.walk(extract_folder):
                    for file in files:
                        if lang == "python" and file in ["main.py", "bot.py", "app.py"]:
                            main_file = os.path.join(root, file)
                            break
                        elif lang == "nodejs" and file in ["index.js", "server.js", "app.js"]:
                            main_file = os.path.join(root, file)
                            break
                    if main_file: break
                
                # If standard names not found, run the first valid script
                if not main_file:
                    for root, dirs, files in os.walk(extract_folder):
                        for file in files:
                            if (lang == "python" and file.endswith(".py")) or (lang == "nodejs" and file.endswith(".js")):
                                main_file = os.path.join(root, file)
                                break
                        if main_file: break
                
                if not main_file:
                    bot.send_message(chat_id, "❌ Error: Could not find any valid .py or .js file in the ZIP.")
                    return
                
                cmd = ['python', main_file] if lang == "python" else ['node', main_file]
                proc = subprocess.Popen(cmd, cwd=os.path.dirname(main_file), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                running_processes[str(chat_id)] = proc
                
                bot.send_message(chat_id, f"🚀 **ZIP Hosted Successfully!** 🎉\n▶️ Running: `{os.path.basename(main_file)}`", parse_mode="Markdown", reply_markup=get_main_keyboard(chat_id))
                del user_states[chat_id]
                return
                
            # --- IF USER SENDS A NORMAL FILE (.py or .js) ---
            else:
                filepath = os.path.join(SAVE_FOLDER, f"{chat_id}---{time_safe}---{fname}---{original_name}")
                file_info = bot.get_file(message.document.file_id)
                with open(filepath, 'wb') as f: f.write(bot.download_file(file_info.file_path))
                
                cmd = ['python', filepath] if lang == "python" else ['node', filepath]
                proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                running_processes[str(chat_id)] = proc
                
                bot.send_message(chat_id, f"🚀 **Code Hosted Successfully!** 🎉", reply_markup=get_main_keyboard(chat_id))
                del user_states[chat_id]
                
        # --- IF USER SENDS TEXT CODE ---
        else:
            ext = ".py" if lang == "python" else ".js"
            original_name = f"text_code{ext}"
            filepath = os.path.join(SAVE_FOLDER, f"{chat_id}---{time_safe}---{fname}---{original_name}")
            with open(filepath, "w", encoding="utf-8") as f: f.write(message.text)

            cmd = ['python', filepath] if lang == "python" else ['node', filepath]
            proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            running_processes[str(chat_id)] = proc
            
            bot.send_message(chat_id, f"🚀 **Code Hosted Successfully!** 🎉", reply_markup=get_main_keyboard(chat_id))
            del user_states[chat_id]
            
    except Exception as e:
        bot.reply_to(message, f"❌ Error: {str(e)}")

# --- FLASK KEEP-ALIVE SERVER (ADDED FOR RENDER/UPTIMEROBOT) ---
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is alive and running!"

def run_server():
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

def keep_alive():
    t = Thread(target=run_server)
    t.start()

# --- MAIN LOOP ---
if __name__ == "__main__":
    print("🚀 Ultimate Viral & Super Admin Platform is starting...")
    bot.remove_webhook()
    keep_alive() 
    time.sleep(1)
    
    while True:
        try:
            bot.polling(none_stop=True, timeout=60, long_polling_timeout=60)
        except Exception as e:
            print(f"⚠️ Polling Error: {str(e)}")
            time.sleep(5)
