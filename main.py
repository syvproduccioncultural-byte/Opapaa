from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters
import requests
import uuid
import random
import string
import json
import re
import asyncio

# توكن البوت
BOT_TOKEN = "7960787404:AAERU--5EHcpLgC-e0KaF7xsvLp7wlp5LxM"

# معرف المشرف
ADMIN_ID = 7748668201  # ← ضع هنا Telegram ID الخاص بك

# بدء البوت
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 أرسل الإيميل أو اليوزر الخاص بحساب إنستغرام لإرسال رابط استعادة كلمة المرور.\n\n"
        "⚙️ المطور: @Loosbieh"
    )

# استقبال اليوزر
async def handle_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_input = update.message.text.strip()
    context.user_data["target_user"] = user_input

    keyboard = [
        [
            InlineKeyboardButton("إرسال عبر الاتصال الأول", callback_data="send_primary"),
            InlineKeyboardButton("إرسال عبر الاتصال الثاني", callback_data="send_secondary"),
        ],
        [
            InlineKeyboardButton("إرسال عبر الاتصال الثالث", callback_data="send_third"),
            InlineKeyboardButton("إرسال عبر الاتصال الرابع", callback_data="send_fourth"),
        ],
        [
            InlineKeyboardButton("إرسال ريست من جميع الاتصالات", callback_data="send_all")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        f"اختر طريقة إرسال رابط الاستعادة لحساب: {user_input}",
        reply_markup=reply_markup
    )

# استخراج البريد المشفر من الاستجابة
def extract_obfuscated_email(response_text):
    try:
        data = json.loads(response_text)
        if "obfuscated_email" in data:
            return data["obfuscated_email"]
        elif "email" in data:
            email = data["email"]
            if '@' in email:
                parts = email.split('@')
                username = parts[0]
                domain = parts[1]
                if len(username) > 2:
                    return username[0] + '*' * (len(username) - 2) + username[-1] + '@' + domain
                return email
    except:
        pass
    
    # البحث عن نمط البريد المشفر في النص
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    match = re.search(email_pattern, response_text)
    if match:
        email = match.group(0)
        # تحويل البريد إلى الشكل المشفر (s****f@gmail.com)
        if '@' in email:
            parts = email.split('@')
            username = parts[0]
            domain = parts[1]
            if len(username) > 2:
                obfuscated = username[0] + '*' * (len(username) - 2) + username[-1] + '@' + domain
                return obfuscated
            else:
                return '*' * len(username) + '@' + domain
        return email
    
    return None

# استخراج الرقم المشفر من الاستجابة
def extract_obfuscated_phone(response_text):
    try:
        data = json.loads(response_text)
        if "obfuscated_phone" in data:
            return data["obfuscated_phone"]
        elif "phone_number" in data:
            phone = data["phone_number"]
            if len(phone) > 4:
                return '*' * (len(phone) - 4) + phone[-4:]
            return phone
    except:
        pass
    
    # البحث عن نمط الرقم في النص
    phone_pattern = r'\+\d{10,15}'
    match = re.search(phone_pattern, response_text)
    if match:
        phone = match.group(0)
        if len(phone) > 4:
            return '*' * (len(phone) - 4) + phone[-4:]
        return phone
    
    return None

# استخراج المعلومات المشفرة من الاستجابة
def extract_contact_info(response_text):
    email = extract_obfuscated_email(response_text)
    if email:
        return email
    
    phone = extract_obfuscated_phone(response_text)
    if phone:
        return phone
    
    return None

# الاتصال الأول
def send_reset_primary(user):
    url = "https://i.instagram.com/api/v1/accounts/send_password_reset/"
    data = {
        "_csrftoken": "".join(random.choices(string.ascii_letters + string.digits, k=32)),
        "username": user,
        "guid": str(uuid.uuid4()),
        "device_id": str(uuid.uuid4())
    }
    headers = {
        "user-agent": f"Instagram 150.0.0.0.000 Android (29/10; 300dpi; 720x1440; "
                      f"{''.join(random.choices(string.ascii_lowercase + string.digits, k=16))}/"
                      f"{''.join(random.choices(string.ascii_lowercase + string.digits, k=16))}; en_GB;)"
    }

    try:
        response = requests.post(url, headers=headers, data=data, timeout=10)
        if response.ok and ('"obfuscated_email"' in response.text or 'email' in response.text.lower() or 'phone' in response.text.lower()):
            contact_info = extract_contact_info(response.text)
            if contact_info:
                return True, f"✅ الاتصال الأول: تم إرسال رابط الاستعادة إلى: {contact_info}", contact_info
            else:
                return True, "✅ الاتصال الأول: تم إرسال رابط الاستعادة.", None
        else:
            return False, "❌ الاتصال الأول: لم يتم إرسال ريست.", None
    except Exception as e:
        return False, f"❌ الاتصال الأول: خطأ في الإرسال - {str(e)}", None

# الاتصال الثاني
def send_reset_secondary(user):
    url = "https://www.instagram.com/accounts/account_recovery_send_ajax/"
    headers = {
        "accept": "*/*",
        "accept-encoding": "gzip,deflate,br",
        "accept-language": "ar,en-US;q=0.9,en;q=0.8",
        "content-type": "application/x-www-form-urlencoded",
        "origin": "https://www.instagram.com",
        "referer": "https://www.instagram.com/accounts/password/reset/",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/85.0.4183.83 Safari/537.36",
        "x-csrftoken": "j4u26vxxC6D7eE63HhBde0ahZeN4mVfK",
        "x-ig-app-id": "936619743392459"
    }
    data = {"email_or_username": user, "recaptcha_challenge_field": ""}
    
    try:
        response = requests.post(url, headers=headers, data=data, timeout=10)
        if response.status_code == 200:
            contact_info = extract_contact_info(response.text)
            if contact_info:
                return True, f"✅ الاتصال الثاني: تم إرسال رابط الاستعادة إلى: {contact_info}", contact_info
            else:
                return True, "✅ الاتصال الثاني: تم إرسال رابط الاستعادة.", None
        else:
            return False, "❌ الاتصال الثاني: لم يتم إرسال ريست.", None
    except Exception as e:
        return False, f"❌ الاتصال الثاني: خطأ في الإرسال - {str(e)}", None

# الاتصال الثالث
def send_reset_third(user):
    url = "https://i.instagram.com/api/v1/accounts/send_recovery_flow_email/"
    headers = {
        'X-Ig-Www-Claim': '0',
        'X-Ig-Connection-Type': 'WIFI',
        'X-Ig-Capabilities': '3brTv10=',
        'X-Ig-App-Id': '567067343352427',
        'User-Agent': 'Instagram 219.0.0.12.117 Android (25/7.1.2; 240dpi; 1280x720; samsung; SM-G977N; beyond1q; qcom; en_US; 346138365)',
        'Accept-Language': 'en-US',
        'X-Mid': 'YjKpKwABAAEBChfhQ0jDY79zjPt4',
        'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
        'Accept-Encoding': 'gzip, deflate'
    }
    data = {
        "adid": str(uuid.uuid4()),
        "query": user,
        "guid": str(uuid.uuid4()),
        "device_id": str(uuid.uuid4()),
        "waterfall_id": str(uuid.uuid4())
    }

    try:
        response = requests.post(url, headers=headers, data=data, timeout=10)
        if response.status_code == 200 and ("email" in response.text or "obfuscated_email" in response.text or "phone" in response.text):
            contact_info = extract_contact_info(response.text)
            if contact_info:
                return True, f"✅ الاتصال الثالث: تم إرسال رابط الاستعادة إلى: {contact_info}", contact_info
            else:
                return True, "✅ الاتصال الثالث: تم إرسال رابط الاستعادة.", None
        else:
            return False, "❌ الاتصال الثالث: لم يتم إرسال ريست.", None
    except Exception as e:
        return False, f"❌ الاتصال الثالث: خطأ في الإرسال - {str(e)}", None

# الاتصال الرابع
def send_reset_fourth(user):
    url = "https://i.instagram.com/api/v1/accounts/send_recovery_flow_email/"
    headers = {
        'X-Ig-Www-Claim': '0',
        'X-Ig-Connection-Type': 'WIFI',
        'X-Ig-Capabilities': '3brTv10=',
        'X-Ig-App-Id': '567067343352427',
        'User-Agent': 'Instagram 219.0.0.12.117 Android (25/7.1.2; 240dpi; 1280x720; samsung; SM-G977N; beyond1q; qcom; en_US; 346138365)',
        'Accept-Language': 'en-US',
        'X-Mid': 'YjKpKwABAAEBChfhQ0jDY79zjPt4',
        'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
        'Accept-Encoding': 'gzip, deflate'
    }

    data = {
        "adid": str(uuid.uuid4()),
        "query": user,
        "guid": str(uuid.uuid4()),
        "device_id": str(uuid.uuid4()),
        "waterfall_id": str(uuid.uuid4())
    }

    try:
        response = requests.post(url, headers=headers, data=data, timeout=10)
        if "email" in response.text or "email_masked" in response.text or "obfuscated_email" in response.text or "phone" in response.text:
            contact_info = extract_contact_info(response.text)
            if contact_info:
                return True, f"✅ الاتصال الرابع: تم إرسال رابط الاستعادة إلى: {contact_info}", contact_info
            else:
                return True, "✅ الاتصال الرابع: تم إرسال رابط الاستعادة.", None
        else:
            return False, "❌ الاتصال الرابع: لم يتم إرسال ريست.", None
    except Exception as e:
        return False, f"❌ الاتصال الرابع: خطأ في الإرسال - {str(e)}", None

# معالجة الأزرار
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user = context.user_data.get("target_user")
    if not user:
        await query.edit_message_text("⚠️ حدث خطأ: لم يتم تحديد المستخدم. أرسل اسم المستخدم أو الإيميل أولاً.")
        return

    if query.data == "send_primary":
        await query.edit_message_text(f"⏳ يتم إرسال الطلب عبر الاتصال الأول إلى: {user} ...")
        success, msg, contact_info = send_reset_primary(user)
        await query.edit_message_text(msg + "\n\n⚙️ المطور: @Loosbieh")

    elif query.data == "send_secondary":
        await query.edit_message_text(f"⏳ يتم إرسال الطلب عبر الاتصال الثاني إلى: {user} ...")
        success, msg, contact_info = send_reset_secondary(user)
        await query.edit_message_text(msg + "\n\n⚙️ المطور: @Loosbieh")

    elif query.data == "send_third":
        await query.edit_message_text(f"⏳ يتم إرسال الطلب عبر الاتصال الثالث إلى: {user} ...")
        success, msg, contact_info = send_reset_third(user)
        await query.edit_message_text(msg + "\n\n⚙️ المطور: @Loosbieh")

    elif query.data == "send_fourth":
        await query.edit_message_text(f"⏳ يتم إرسال الطلب عبر الاتصال الرابع إلى: {user} ...")
        success, msg, contact_info = send_reset_fourth(user)
        await query.edit_message_text(msg + "\n\n⚙️ المطور: @Loosbieh")

    elif query.data == "send_all":
        await query.edit_message_text(f"⏳ يتم الآن إرسال رابط الاستعادة من جميع الاتصالات لـ: {user} ...")

        admin_message = await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=f"📨 محاولة استعادة: @{user}\n\n✅ تم إرسال ريست عدد: 0\n❌ لم يتم إرسال ريست عدد: 0\n\n⚙️ المطور: @Loosbieh"
        )

        success_count = 0
        failure_count = 0
        results = []
        contact_infos = set()  # لتخزين معلومات الاتصال الفريدة
        detailed_results = []  # لتخزين النتائج المفصلة

        connections = [
            ("الاتصال الأول", send_reset_primary),
            ("الاتصال الثاني", send_reset_secondary),
            ("الاتصال الثالث", send_reset_third),
            ("الاتصال الرابع", send_reset_fourth)
        ]

        for name, func in connections:
            success, msg, contact_info = func(user)
            if success:
                success_count += 1
                
                # استخراج معلومات الاتصال من الرسالة
                if contact_info:
                    contact_infos.add(contact_info)
                    results.append(f"✅ {name}: ناجح - تم الإرسال إلى: {contact_info}")
                    detailed_results.append(f"✅ {name}: ناجح - تم الإرسال إلى: {contact_info}")
                else:
                    results.append(f"✅ {name}: ناجح")
                    detailed_results.append(f"✅ {name}: ناجح")
            else:
                failure_count += 1
                results.append(f"❌ {name}: فشل")
                detailed_results.append(f"❌ {name}: فشل - {msg}")

            try:
                await context.bot.edit_message_text(
                    chat_id=ADMIN_ID,
                    message_id=admin_message.message_id,
                    text=f"📨 محاولة استعادة: @{user}\n\n✅ تم إرسال ريست عدد: {success_count}\n❌ لم يتم إرسال ريست عدد: {failure_count}\n\n⚙️ المطور: @Loosbieh"
                )
            except Exception as e:
                print(f"❌ لم يتم تعديل رسالة المشرف: {e}")

            # تأخير بسيط بين كل اتصال
            await asyncio.sleep(1)

        # إنشاء نص النتائج مع معلومات الاتصال
        result_text = "\n".join(results)
        
        # إضافة معلومات الاتصال إذا وجدت
        contact_info_text = ""
        if contact_infos:
            contact_info_text = f"\n\n📧 معلومات الاتصال المستهدفة:\n" + "\n".join([f"• {info}" for info in contact_infos])

        # النتيجة للمستخدم
        await query.edit_message_text(
            f"📨 نتيجة استعادة: @{user}\n\n✅ تم إرسال ريست عدد: {success_count}\n❌ لم يتم إرسال ريست عدد: {failure_count}{contact_info_text}\n\n{result_text}\n\n⚙️ المطور: @Loosbieh"
        )

        # إرسال تقرير مفصل للادمن
        detailed_report = f"""
📊 تقرير مفصل لاستعادة كلمة المرور

🎯 المستهدف: @{user}
✅ الطلبات الناجحة: {success_count}
❌ الطلبات الفاشلة: {failure_count}

📧 معلومات الاتصال المستهدفة:
{chr(10).join([f'• {info}' for info in contact_infos]) if contact_infos else '• لا توجد معلومات اتصال'}

📋 النتائج التفصيلية:
{chr(10).join(detailed_results)}

👤 مرسل الطلب: @{update.effective_user.username if update.effective_user.username else 'غير معروف'}
🆔 ID المرسل: {update.effective_user.id}
⏰ الوقت: {update.effective_message.date}

⚙️ المطور: @Loosbieh
        """.strip()

        try:
            await context.bot.send_message(
                chat_id=ADMIN_ID,
                text=detailed_report
            )
        except Exception as e:
            print(f"❌ فشل إرسال التقرير للادمن: {e}")

# تشغيل البوت
def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_input))
    app.add_handler(CallbackQueryHandler(button_handler))

    print("🤖 Telegram bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
