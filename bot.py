from telegram import (
    Update,
    ReplyKeyboardMarkup,
    InlineKeyboardMarkup,
    InlineKeyboardButton
    
)
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters
)
import sqlite3

TOKEN = "8766062671:AAFy8og4OCRJrOL8W5nKrA4FAT28VDYfIFs"

REGISTER_URL = "https://saytingiz-linki.com/register"
PAYMENT_URL = "https://saytingiz-linki.com/payment"

DB_NAME = "clinic.db"

CLINIC_NAME = "MedAI Clinic"
CLINIC_PHONE = "+998 88 290 41 51"
CLINIC_ADDRESS = "Termiz shahri, Klinik ko‘chasi 10-uy"
CLINIC_WORKTIME = "Dushanba - Shanba, 08:00 - 18:00"

SEARCH_MODE_USERS = set()


# =========================
# DATABASE
# =========================
def get_connection():
    return sqlite3.connect(DB_NAME)


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            specialty TEXT NOT NULL,
            experience TEXT,
            phone TEXT,
            telegram TEXT,
            room TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            telegram_user_id INTEGER UNIQUE,
            full_name TEXT,
            phone TEXT,
            is_registered INTEGER DEFAULT 0,
            is_paid INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()


def seed_doctors():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM doctors")
    count = cursor.fetchone()[0]

    if count == 0:
        doctors = [
            ("Dr. Azizbek Karimov", "Kardiolog", "8 yil", "+998901111111", "@dr_azizbek", "12-xona"),
            ("Dr. Mohira Xasanova", "Nevrolog", "6 yil", "+998902222222", "@dr_mohira", "7-xona"),
            ("Dr. Dilshod Ergashev", "Pediatr", "10 yil", "+998903333333", "@dr_dilshod", "5-xona"),
            ("Dr. Sabina Rahimova", "LOR", "7 yil", "+998904444444", "@dr_sabina", "9-xona"),
            ("Dr. Kamola Yuldasheva", "Terapevt", "9 yil", "+998905555555", "@dr_kamola", "3-xona"),
            ("Dr. Shaxzod Alimuhamedov", "Urolog", "11 yil", "+998906666666", "@dr_shaxzod", "14-xona"),
            ("Dr. Nilufar Tursunova", "Ginekolog", "12 yil", "+998907777777", "@dr_nilufar", "8-xona"),
            ("Dr. Bekzod Qodirov", "Dermatolog", "5 yil", "+998908888888", "@dr_bekzod", "6-xona"),
            ("Dr. Javohir Raxmonov", "Endokrinolog", "13 yil", "+998909999999", "@dr_javohir", "10-xona"),
            ("Dr. Zarnigor Ismoilova", "Oftalmolog", "8 yil", "+998901234567", "@dr_zarnigor", "11-xona"),
            ("Dr. Sherzod Abdukarimov", "Stomatolog", "15 yil", "+998901212121", "@dr_sherzod", "4-xona"),
            ("Dr. Laylo Hamdamova", "Psixolog", "6 yil", "+998901313131", "@dr_laylo", "2-xona")
        ]

        cursor.executemany("""
            INSERT INTO doctors (full_name, specialty, experience, phone, telegram, room)
            VALUES (?, ?, ?, ?, ?, ?)
        """, doctors)

    cursor.execute("SELECT COUNT(*) FROM patients")
    patient_count = cursor.fetchone()[0]

    if patient_count == 0:
        patients = [
            (111111111, "Test User 1", "+998900000001", 1, 1),
            (222222222, "Test User 2", "+998900000002", 1, 0)
        ]

        cursor.executemany("""
            INSERT INTO patients (telegram_user_id, full_name, phone, is_registered, is_paid)
            VALUES (?, ?, ?, ?, ?)
        """, patients)

    conn.commit()
    conn.close()


def get_doctors(page=1, per_page=5):
    offset = (page - 1) * per_page
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, full_name, specialty, experience, phone, telegram, room
        FROM doctors
        ORDER BY full_name ASC
        LIMIT ? OFFSET ?
    """, (per_page, offset))

    rows = cursor.fetchall()
    conn.close()
    return rows


def get_total_doctors_count():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM doctors")
    count = cursor.fetchone()[0]
    conn.close()
    return count


def get_doctor_by_id(doctor_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, full_name, specialty, experience, phone, telegram, room
        FROM doctors
        WHERE id = ?
    """, (doctor_id,))

    row = cursor.fetchone()
    conn.close()
    return row


def search_doctors_by_name_or_specialty(query):
    conn = get_connection()
    cursor = conn.cursor()

    words = query.strip().split()

    if not words:
        conn.close()
        return []

    sql = """
        SELECT id, full_name, specialty, experience, phone, telegram, room
        FROM doctors
        WHERE
    """

    conditions = []
    params = []

    for word in words:
        conditions.append("(LOWER(full_name) LIKE ? OR LOWER(specialty) LIKE ?)")
        like_word = f"%{word.lower()}%"
        params.extend([like_word, like_word])

    sql += " AND ".join(conditions)
    sql += " ORDER BY full_name ASC"

    cursor.execute(sql, params)
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_patient_status(telegram_user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT is_registered, is_paid
        FROM patients
        WHERE telegram_user_id = ?
    """, (telegram_user_id,))

    row = cursor.fetchone()
    conn.close()
    return row


# =========================
# KEYBOARDS
# =========================
def get_main_keyboard():
    buttons = [
        ["🩺 Shifokorlar", "🔎 Qidirish"],
        ["✅ Holatimni tekshirish", "🏥 Klinika haqida"],
        ["📞 Aloqa", "🔄 Qayta boshlash"]
    ]
    return ReplyKeyboardMarkup(buttons, resize_keyboard=True)


def build_doctors_keyboard(page=1, per_page=5):
    doctors = get_doctors(page=page, per_page=per_page)
    total = get_total_doctors_count()

    keyboard = []

    for doctor in doctors:
        doctor_id, full_name, specialty, _, _, _, _ = doctor
        keyboard.append([
            InlineKeyboardButton(
                f"{full_name} - {specialty}",
                callback_data=f"doctor_{doctor_id}"
            )
        ])

    nav_row = []
    if page > 1:
        nav_row.append(InlineKeyboardButton("⬅️ Oldingi", callback_data=f"page_{page-1}"))

    if page * per_page < total:
        nav_row.append(InlineKeyboardButton("Keyingi ➡️", callback_data=f"page_{page+1}"))

    if nav_row:
        keyboard.append(nav_row)

    keyboard.append([InlineKeyboardButton("🏠 Bosh menyu", callback_data="back_main")])

    return InlineKeyboardMarkup(keyboard)


def build_search_results_keyboard(results):
    keyboard = []
    for doctor in results:
        doctor_id, full_name, specialty, _, _, _, _ = doctor
        keyboard.append([
            InlineKeyboardButton(
                f"{full_name} - {specialty}",
                callback_data=f"doctor_{doctor_id}"
            )
        ])
    keyboard.append([InlineKeyboardButton("🏠 Bosh menyu", callback_data="back_main")])
    return InlineKeyboardMarkup(keyboard)


def build_contact_button(doctor_id):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📲 Bog‘lanish", callback_data=f"contact_{doctor_id}")],
        [InlineKeyboardButton("⬅️ Shifokorlar", callback_data="page_1")]
    ])


def build_register_payment_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📝 Ro‘yxatdan o‘tish", url=REGISTER_URL)],
        [InlineKeyboardButton("💳 To‘lov qilish", url=PAYMENT_URL)]
    ])


def build_payment_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("💳 To‘lov qilish", url=PAYMENT_URL)]
    ])


# =========================
# HELPERS
# =========================
def is_registered_and_paid(user_id):
    status = get_patient_status(user_id)
    if not status:
        return False

    is_registered, is_paid = status
    return is_registered == 1 and is_paid == 1


def format_doctor_info(doctor):
    _, full_name, specialty, experience, _, _, room = doctor

    return (
        f"👨‍⚕️ {full_name}\n\n"
        f"📚 Mutaxassisligi: {specialty}\n"
        f"🕒 Tajribasi: {experience}\n"
        f"🚪 Xona: {room}\n\n"
        f"Agar siz ro‘yxatdan o‘tgan va to‘lov qilgan bo‘lsangiz, "
        f"ushbu shifokor bilan bog‘lanishingiz mumkin."
    )


def format_contact_info(doctor):
    _, full_name, specialty, _, phone, telegram_username, room = doctor

    return (
        f"📞 Bog‘lanish ma’lumotlari:\n\n"
        f"👨‍⚕️ {full_name}\n"
        f"📚 {specialty}\n"
        f"☎️ Telefon: {phone}\n"
        f"💬 Telegram: {telegram_username}\n"
        f"🚪 Xona: {room}"
    )


# =========================
# COMMANDS
# =========================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    SEARCH_MODE_USERS.discard(update.effective_user.id)

    await update.message.reply_text(
        f"Assalomu alaykum.\n\n"
        f"{CLINIC_NAME} botiga xush kelibsiz.\n\n"
        f"Bu bot orqali:\n"
        f"• shifokorlar ro‘yxatini ko‘rishingiz\n"
        f"• qidirishingiz\n"
        f"• ro‘yxatdan o‘tish va to‘lov qilish havolasiga o‘tishingiz\n"
        f"• to‘lov tasdiqlansa shifokor bilan bog‘lanishingiz mumkin.",
        reply_markup=get_main_keyboard()
    )


async def show_doctors(update: Update, context: ContextTypes.DEFAULT_TYPE):
    SEARCH_MODE_USERS.discard(update.effective_user.id)

    await update.message.reply_text(
        "🩺 Shifokorlar ro‘yxati:",
        reply_markup=build_doctors_keyboard(page=1, per_page=5)
    )


async def clinic_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"🏥 {CLINIC_NAME}\n\n"
        f"📍 Manzil: {CLINIC_ADDRESS}\n"
        f"☎️ Telefon: {CLINIC_PHONE}\n"
        f"🕒 Ish vaqti: {CLINIC_WORKTIME}",
        reply_markup=get_main_keyboard()
    )


async def contact_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"📞 Aloqa:\n\n"
        f"🏥 {CLINIC_NAME}\n"
        f"☎️ {CLINIC_PHONE}\n"
        f"📍 {CLINIC_ADDRESS}",
        reply_markup=get_main_keyboard()
    )


async def status_check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    status = get_patient_status(user_id)

    if not status:
        await update.message.reply_text(
            "❌ Siz hali ro‘yxatdan o‘tmagansiz.\n\n"
            "Avval saytda ro‘yxatdan o‘ting va keyin to‘lov qiling.",
            reply_markup=get_main_keyboard()
        )
        await update.message.reply_text(
            "Quyidagi tugmalar orqali davom eting:",
            reply_markup=build_register_payment_keyboard()
        )
        return

    is_registered, is_paid = status

    if is_registered == 1 and is_paid == 1:
        await update.message.reply_text(
            "✅ Siz ro‘yxatdan o‘tgansiz.\n✅ To‘lov tasdiqlangan.\n\nSiz shifokorlar bilan bog‘lana olasiz.",
            reply_markup=get_main_keyboard()
        )
        return

    if is_registered == 1 and is_paid == 0:
        await update.message.reply_text(
            "✅ Siz ro‘yxatdan o‘tgansiz.\n❌ To‘lov hali qilinmagan yoki tasdiqlanmagan.",
            reply_markup=get_main_keyboard()
        )
        await update.message.reply_text(
            "Davom etish uchun to‘lov qiling:",
            reply_markup=build_payment_keyboard()
        )
        return

    await update.message.reply_text(
        "❌ Siz hali ro‘yxatdan o‘tmagansiz.",
        reply_markup=get_main_keyboard()
    )
    await update.message.reply_text(
        "Quyidagi tugmalar orqali davom eting:",
        reply_markup=build_register_payment_keyboard()
    )


async def search_mode(update: Update, context: ContextTypes.DEFAULT_TYPE):
    SEARCH_MODE_USERS.add(update.effective_user.id)
    await update.message.reply_text(
        "Shifokor ismi yoki mutaxassisligini yozing.\n\n"
        "Masalan:\n"
        "kardiolog\n"
        "Azizbek\n"
        "Dilshod pediatr",
        reply_markup=get_main_keyboard()
    )


# =========================
# MESSAGES
# =========================
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    lower_text = text.lower()
    user_id = update.effective_user.id

    if lower_text == "🩺 shifokorlar":
        await show_doctors(update, context)
        return

    if lower_text == "🔎 qidirish":
        await search_mode(update, context)
        return

    if lower_text == "✅ holatimni tekshirish":
        await status_check(update, context)
        return

    if lower_text == "🏥 klinika haqida":
        await clinic_info(update, context)
        return

    if lower_text == "📞 aloqa":
        await contact_info(update, context)
        return

    if lower_text == "🔄 qayta boshlash":
        await start(update, context)
        return

    if user_id in SEARCH_MODE_USERS:
        clean_text = " ".join(text.split())
        results = search_doctors_by_name_or_specialty(clean_text)

        if results:
            await update.message.reply_text(
                f"🔎 '{clean_text}' bo‘yicha natijalar:",
                reply_markup=build_search_results_keyboard(results)
            )
        else:
            await update.message.reply_text(
                "Hech narsa topilmadi.\n\n"
                "Masalan alohida yoki birga yozib ko‘ring:\n"
                "pediatr\n"
                "Dilshod\n"
                "Dilshod pediatr",
                reply_markup=get_main_keyboard()
            )

        SEARCH_MODE_USERS.discard(user_id)
        return

    await update.message.reply_text(
        "Iltimos, menyudan foydalaning.",
        reply_markup=get_main_keyboard()
    )


# =========================
# INLINE BUTTONS
# =========================
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    data = query.data

    await query.answer()

    if data == "back_main":
        await query.message.reply_text(
            "Bosh menyuga qaytdingiz.",
            reply_markup=get_main_keyboard()
        )
        return

    if data.startswith("page_"):
        page = int(data.split("_")[1])
        await query.message.reply_text(
            f"🩺 Shifokorlar ro‘yxati (sahifa {page}):",
            reply_markup=build_doctors_keyboard(page=page, per_page=5)
        )
        return

    if data.startswith("doctor_"):
        doctor_id = int(data.split("_")[1])
        doctor = get_doctor_by_id(doctor_id)

        if not doctor:
            await query.message.reply_text("Shifokor topilmadi.")
            return

        await query.message.reply_text(
            format_doctor_info(doctor),
            reply_markup=build_contact_button(doctor_id)
        )
        return

    if data.startswith("contact_"):
        doctor_id = int(data.split("_")[1])
        doctor = get_doctor_by_id(doctor_id)

        if not doctor:
            await query.message.reply_text("Shifokor topilmadi.")
            return

        if is_registered_and_paid(user_id):
            await query.message.reply_text(
                format_contact_info(doctor),
                reply_markup=get_main_keyboard()
            )
        else:
            status = get_patient_status(user_id)

            if not status:
                await query.message.reply_text(
                    "❌ Siz hali ro‘yxatdan o‘tmagansiz.\n\n"
                    "Shifokor bilan bog‘lanish uchun avval ro‘yxatdan o‘ting va to‘lov qiling.",
                    reply_markup=get_main_keyboard()
                )
                await query.message.reply_text(
                    "Davom etish uchun tugmalardan foydalaning:",
                    reply_markup=build_register_payment_keyboard()
                )
                return

            is_registered, is_paid = status

            if is_registered == 1 and is_paid == 0:
                await query.message.reply_text(
                    "❌ Siz ro‘yxatdan o‘tgansiz, lekin to‘lov hali tasdiqlanmagan.",
                    reply_markup=get_main_keyboard()
                )
                await query.message.reply_text(
                    "To‘lov qilish uchun tugmani bosing:",
                    reply_markup=build_payment_keyboard()
                )
                return

            await query.message.reply_text(
                "❌ Avval ro‘yxatdan o‘ting va to‘lov qiling.",
                reply_markup=get_main_keyboard()
            )
            await query.message.reply_text(
                "Davom etish uchun tugmalar:",
                reply_markup=build_register_payment_keyboard()
            )


# =========================
# MAIN
# =========================
def main():
    init_db()
    seed_doctors()

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("doctors", show_doctors))
    app.add_handler(CommandHandler("search", search_mode))
    app.add_handler(CommandHandler("status", status_check))
    app.add_handler(CommandHandler("clinic", clinic_info))
    app.add_handler(CommandHandler("contact", contact_info))

    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("Klinika bot ishga tushdi ✅")
    app.run_polling()


if __name__ == "__main__":
    main()