from email_validator import validate_email, EmailNotValidError

bot = 1
info = None

def email_checker(bot, message):
    global info
    sent = bot.send_message(message.chat.id, 'Поиск..')

    email = message.text.strip()
    
    try:
        info = 'Результаты поиска MindLock:\n\n'
        info += f'Email: <code>{validate_email(email).email}</code>\n'
        info += f'Valid: True\n'
        info += f'Local: {validate_email(email).local_part}'
    except Exception:
        info = 'Результаты поиска MindLock:\n\n'
        info += f'Email: <code>{email}</code>\n'
        info += f'Valid: False\n'

    bot.edit_message_text(
        chat_id=sent.chat.id,
        message_id=sent.message_id,
        parse_mode="HTML",
        text=info
        )
