#!/usr/bin/env python3
"""
Surgery I — Faculty Contact Bot for Telegram
============================================
Send any doctor's name and get their KSAU-HS and NGHA emails instantly.
"""

import os
import logging
from difflib import SequenceMatcher
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, ContextTypes, filters
)

# ── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    format="%(asctime)s │ %(levelname)s │ %(name)s │ %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ── Faculty Data ──────────────────────────────────────────────────────────────
FACULTY = [
    {"id": 1,  "name": "Dr. Lolwah Abdullah Alriyees",         "ksau": "riyeesl.n@ksau-hs.edu.sa",    "ngha": "RiyeesL@mngha.med.sa"},
    {"id": 2,  "name": "Dr. Sultan Ibrahim Al Habdan",          "ksau": "habdans@ksau-hs.edu.sa",       "ngha": "HabdanS@mngha.med.sa"},
    {"id": 3,  "name": "Dr. Ibrahim Tawfiq Al Babtain",         "ksau": "albabtainba.n@ksau-hs.edu.sa", "ngha": "albabtainib@mngha.med.sa"},
    {"id": 4,  "name": "Dr. Nahar Abdullah Al Selaim",          "ksau": "Selaimn@ksau-hs.edu.sa",       "ngha": "AlSelaimAb@mngha.med.sa"},
    {"id": 5,  "name": "Dr. Raed Ibrahim Al Shalfan",           "ksau": None,                           "ngha": "alshalfanra@mngha.med.sa"},
    {"id": 6,  "name": "Dr. Rifan Aedh Al Yami",                "ksau": None,                           "ngha": "alyamiri@mngha.med.sa"},
    {"id": 7,  "name": "Dr. Mohammed Talal Al Damry",           "ksau": "damrym@ksau-hs.edu.sa",        "ngha": None},
    {"id": 8,  "name": "Dr. Saad Ahmad Al Shehri",              "ksau": "shehris.n@ksau-hs.edu.sa",     "ngha": "ShehriS@mngha.med.sa"},
    {"id": 9,  "name": "Dr. Ali Audah Al Zahrani",              "ksau": "zahraniaa.n@ksau-hs.edu.sa",   "ngha": "zahraniAA@mngha.med.sa"},
    {"id": 10, "name": "Dr. Nayef Awad Alzahrani",              "ksau": None,                           "ngha": "zahranina2@mngha.med.sa"},
    {"id": 11, "name": "Dr. Heythem Abdullah Al Zamel",         "ksau": "zamelh.n@ksau-hs.edu.sa",      "ngha": "ZamelH@mngha.med.sa"},
    {"id": 12, "name": "Dr. Abdulaziz Abdulah Aldress",         "ksau": None,                           "ngha": "Aldreesab@ngha.med.sa"},
    {"id": 13, "name": "Dr. Mohammed Nasser Al Dosari",         "ksau": "dosarim5.n@ksau-hs.edu.sa",    "ngha": "DosariM5@mngha.med.sa"},
    {"id": 14, "name": "Dr. Saeed Mohammad Al Qahtani",         "ksau": "qahtanis6.n@ksau-hs.edu.sa",   "ngha": "QahtaniS6@mngha.med.sa"},
    {"id": 15, "name": "Dr. Nasir Khan",                        "ksau": "khann@ksau-hs.edu.sa",         "ngha": "khanna3@mngha.med.sa"},
    {"id": 16, "name": "Dr. Thamer Ahmed Al Tayeb",             "ksau": "tayebt.n@ksau-hs.edu.sa",      "ngha": "altayebth@mngha.med.sa"},
    {"id": 17, "name": "Dr. Khaled Mohammed Al Hindawy",        "ksau": "hendawyk.n@ksau-hs.edu.sa",    "ngha": "HendawyK@mngha.med.sa"},
    {"id": 18, "name": "Dr. Mohammed Faisal Al Shaheen",        "ksau": "shaheenm@ksau-hs.edu.sa",      "ngha": "ShaheenMo@mngha.med.sa"},
    {"id": 19, "name": "Dr. Abdulrahman Rashed Al Tamimi",      "ksau": "tamimiab@ksau-hs.edu.sa",      "ngha": "altamimiab@mngha.med.sa"},
    {"id": 20, "name": "Dr. Eidan Abdullah Al Eidan",           "ksau": "eidane.n@ksau-hs.edu.sa",      "ngha": "EidanE@ngha.med.sa"},
    {"id": 21, "name": "Dr. Hussein Mahdi Hameed Al Jawad",     "ksau": "jawadh.n@ksau-hs.edu.sa",      "ngha": "JawadH@mngha.med.sa"},
    {"id": 22, "name": "Dr. Osama Ibrahim Ali Almosallam",      "ksau": None,                           "ngha": "Mosallam@mngha.med.sa"},
    {"id": 23, "name": "Dr. Faten Abdulrahman Saleh Al Robian", "ksau": None,                           "ngha": "Alrobianfa@mngha.med.sa"},
    {"id": 24, "name": "Dr. Mohammed Khabti Al Namshan",        "ksau": "namshanm.n@ksau-hs.edu.sa",    "ngha": "NamshanM@mngha.med.sa"},
    {"id": 25, "name": "Dr. Saud Abdulkareem Al Jadaan",        "ksau": "Jadaans@ksau-hs.edu.sa",       "ngha": "jadaans@mngha.med.sa"},
    {"id": 26, "name": "Dr. Syed Furrukh Arshad Jamil",         "ksau": "jamilsy.n@ksau-hs.edu.sa",     "ngha": "jamilsy@mngha.med.sa"},
    {"id": 27, "name": "Dr. Hussein Abdullah Al Kohlani",       "ksau": "kholanih@ksau-hs.edu.sa",      "ngha": "alkholanihu@mngha.med.sa"},
    {"id": 28, "name": "Dr. Abdelrahman El Kaialy",             "ksau": "elkayali.n@ksau-hs.edu.sa",    "ngha": "elkayali@hotmail.com"},
    {"id": 29, "name": "Dr. Abdulaziz Al Shomar",               "ksau": "shomar.n@ksau-hs.edu.sa",      "ngha": "Dr_shom@hotmail.com"},
    {"id": 30, "name": "Dr. Abdulmohsen Al Zakari",             "ksau": "zakariab.n@ksau-hs.edu.sa",    "ngha": "zakariab@mngha.med.sa"},
    {"id": 31, "name": "Dr. Ali Mohamad Al Bargawi",            "ksau": "bargawia.n@ksau-hs.edu.sa",    "ngha": "BargawiA@mngha.med.sa"},
    {"id": 32, "name": "Dr. Abdullah Mohammed Al Khayal",       "ksau": "khayala@ksau-hs.edu.sa",       "ngha": "KhayalA@mngha.med.sa"},
    {"id": 33, "name": "Dr. Yahia Qasim Ghazwani",              "ksau": "ghazwaniya.n@ksau-hs.edu.sa",  "ngha": "ghazwaniya1@ngha.med.sa"},
    {"id": 34, "name": "Dr. Saad Mohammed Abumelha",            "ksau": "melhas.n@ksau-hs.edu.sa",      "ngha": "MelhaS@mngha.med.sa"},
    {"id": 35, "name": "Dr. Abdulaziz Hussein Al Athel",        "ksau": "ali.n@ksau-hs.edu.sa",         "ngha": "alathelab@mngha.med.sa"},
    {"id": 36, "name": "Dr. Fayez Mohammad Al Modhen",          "ksau": "modhenf.n@ksau-hs.edu.sa",     "ngha": "modhenf@mngha.med.sa"},
    {"id": 37, "name": "Dr. Ahmed Abdullah Al Asker",           "ksau": "askera@ksau-hs.edu.sa",        "ngha": "asker.md@gmail.com"},
    {"id": 38, "name": "Dr. Bader Hamad Al Sikhan",             "ksau": "alsaikhanb@ksau-hs.edu.sa",    "ngha": "Alsaikhanba@mngha.med.sa"},
    {"id": 39, "name": "Dr. Tariq Burki",                       "ksau": None,                           "ngha": "burkita@mngha.med.sa"},
    {"id": 40, "name": "Prof. Maha Al Muneef",                  "ksau": "muneefm.n@ksau-hs.edu.sa",     "ngha": "MuneefM@mngha.med.sa"},
    {"id": 41, "name": "Dr. Bader Othman Albader",              "ksau": "baderb@ksau-hs.edu.sa",        "ngha": "baderba@mngha.med.sa"},
    {"id": 42, "name": "Dr. Tarig Awad Elkarim Abdelgadir",     "ksau": "mohamedt@ksau-hs.edu.sa",      "ngha": None},
    {"id": 43, "name": "Dr. Marawa Ahmed El Hassan Kambal",     "ksau": "kambalm@ksau-hs.edu.sa",       "ngha": None},
]

# ── Search Logic ──────────────────────────────────────────────────────────────
def normalize(s: str) -> str:
    return s.lower().strip()

def clean_query(q: str) -> str:
    import re
    q = normalize(q)
    q = re.sub(r'^(dr\.?|prof\.?)\s*', '', q)
    q = re.sub(r'\b(email|contact|info|address|ngha|ksau)\b', '', q)
    return q.strip()

def search_faculty(query: str) -> list:
    q = clean_query(query)
    if len(q) < 2:
        return []

    tokens = [t for t in q.split() if len(t) > 1]
    if not tokens:
        return []

    scored = []
    for f in FACULTY:
        name_clean = normalize(f["name"])
        name_clean = name_clean.replace("dr. ", "").replace("prof. ", "")
        score = 0
        for token in tokens:
            if token in name_clean:
                score += len(token) * 2
            elif any(word.startswith(token) for word in name_clean.split()):
                score += len(token)
        if score > 0:
            scored.append((score, f))

    scored.sort(key=lambda x: x[0], reverse=True)
    if not scored:
        return []

    top_score = scored[0][0]
    return [f for score, f in scored if score >= top_score * 0.5]

# ── Message Formatters ────────────────────────────────────────────────────────
def format_contact_card(f: dict) -> str:
    lines = [f"👨‍⚕️ *{f['name']}*\n"]
    if f["ksau"]:
        lines.append(f"🏫 *KSAU\\-HS:*\n`{f['ksau'].lower()}`")
    if f["ngha"]:
        lines.append(f"🏥 *NGHA:*\n`{f['ngha'].lower()}`")
    if not f["ksau"] and not f["ngha"]:
        lines.append("_No email on record_")
    return "\n".join(lines)

def escape_md(text: str) -> str:
    """Escape special characters for MarkdownV2."""
    special = r'_[]()~`>#+-=|{}.!'
    for ch in special:
        text = text.replace(ch, f"\\{ch}")
    return text

# ── Handlers ──────────────────────────────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = (
        "👋 *Welcome to Surgery I Contact Bot\\!*\n\n"
        "I have the contact details of all *43 Surgery I faculty members*\\.\n\n"
        "Just type a doctor's name \\(or part of it\\) and I'll find their email instantly\\.\n\n"
        "💡 *Examples:*\n"
        "• `Khan`\n"
        "• `Al Zahrani`\n"
        "• `Mohammed`\n"
        "• `Dr. Shaheen`\n\n"
        "Use /list to see all faculty members\\."
    )
    await update.message.reply_text(msg, parse_mode="MarkdownV2")


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = (
        "🔍 *How to use this bot:*\n\n"
        "Simply send me any part of a doctor's name\\.\n\n"
        "*Commands:*\n"
        "/start \\- Welcome message\n"
        "/list \\- Browse all 43 faculty members\n"
        "/help \\- Show this message\n\n"
        "*Tips:*\n"
        "• You can search by first name, last name, or any part of the name\n"
        "• No need to type 'Dr\\.' — it's optional\n"
        "• Partial names work too \\(e\\.g\\. 'Nasi' finds Nasir Khan\\)"
    )
    await update.message.reply_text(msg, parse_mode="MarkdownV2")


async def list_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show all faculty as inline buttons."""
    buttons = []
    row = []
    for i, f in enumerate(FACULTY):
        # Short display name (last name or key part)
        short = f["name"].replace("Dr. ", "").replace("Prof. ", "")
        parts = short.split()
        label = parts[-1] if len(parts) >= 2 else short
        row.append(InlineKeyboardButton(label, callback_data=f"id:{f['id']}"))
        if len(row) == 3:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)

    await update.message.reply_text(
        "📋 *All Surgery I Faculty* — tap a name to see their contact info:",
        parse_mode="MarkdownV2",
        reply_markup=InlineKeyboardMarkup(buttons),
    )


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data
    if data.startswith("id:"):
        fid = int(data.split(":")[1])
        f = next((x for x in FACULTY if x["id"] == fid), None)
        if f:
            card = format_contact_card(f)
            keyboard = [[InlineKeyboardButton("« Back to list", callback_data="back_list")]]
            await query.edit_message_text(
                card,
                parse_mode="MarkdownV2",
                reply_markup=InlineKeyboardMarkup(keyboard),
            )

    elif data == "back_list":
        buttons = []
        row = []
        for f in FACULTY:
            short = f["name"].replace("Dr. ", "").replace("Prof. ", "")
            parts = short.split()
            label = parts[-1] if len(parts) >= 2 else short
            row.append(InlineKeyboardButton(label, callback_data=f"id:{f['id']}"))
            if len(row) == 3:
                buttons.append(row)
                row = []
        if row:
            buttons.append(row)

        await query.edit_message_text(
            "📋 *All Surgery I Faculty* — tap a name to see their contact info:",
            parse_mode="MarkdownV2",
            reply_markup=InlineKeyboardMarkup(buttons),
        )

    elif data.startswith("pick:"):
        idx = int(data.split(":")[1])
        f = FACULTY[idx] if 0 <= idx < len(FACULTY) else None
        if f:
            card = format_contact_card(f)
            await query.edit_message_text(card, parse_mode="MarkdownV2")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if not text:
        return

    results = search_faculty(text)

    if not results:
        await update.message.reply_text(
            f"❌ No faculty found matching *{escape_md(text)}*\\.\n\nTry a different name or use /list to browse all members\\.",
            parse_mode="MarkdownV2",
        )
        return

    if len(results) == 1:
        card = format_contact_card(results[0])
        await update.message.reply_text(card, parse_mode="MarkdownV2")
        return

    # Multiple results — show as buttons
    buttons = []
    for f in results[:10]:
        buttons.append([InlineKeyboardButton(
            f["name"], callback_data=f"id:{f['id']}"
        )])

    count_note = f" \\(showing top {len(results[:10])}\\)" if len(results) > 10 else ""
    await update.message.reply_text(
        f"🔍 Found *{escape_md(str(len(results)))}* matches for *{escape_md(text)}*{count_note} — tap to view contact info:",
        parse_mode="MarkdownV2",
        reply_markup=InlineKeyboardMarkup(buttons),
    )


async def unknown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "I only understand names\\! Try typing a doctor's name like `Khan` or `Al Zahrani`\\.",
        parse_mode="MarkdownV2",
    )

# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        raise ValueError("❌ TELEGRAM_BOT_TOKEN environment variable is not set!")

    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("list", list_command))
    app.add_handler(CallbackQueryHandler(button_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(MessageHandler(filters.COMMAND, unknown))

    logger.info("🤖 Surgery I Contact Bot is running...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
