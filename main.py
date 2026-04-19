print('Bot starting..')

import telebot, telethon, requests, json, sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), 'Module'))
from telebot import apihelper

import asyncio, time
from search_username import search_username
from phone_info import *
from bomber import handle_bomb
from Email_deep import email_checker
from fio_search import search, init_session
from EndIP import search_ip

import vk_api, requests
from vk_api.exceptions import ApiError
from telebot import types

#asyncio.run(init_session())

Token = "8464621304:AAHiIQ5CcR-LN0kGRc1b05kK9aK95ooa7No"
bot = telebot.TeleBot(Token)

subscription = False

sent = None

data = [
        6221070943,
        1802480826,
        1884798871,
        1348360004,
        1044976329
        ]

@bot.message_handler(commands=['start'])
def start(message):
    global subscription
    
    subscription = False
    
    if message.chat.id in data:
        subscription = True
            
    markup = types.InlineKeyboardMarkup(row_width=4)

    phone_but = types.InlineKeyboardButton('Телефон', callback_data="Телефон")
    Us_but = types.InlineKeyboardButton('Юзернейм', callback_data="username")
    email_but = types.InlineKeyboardButton('Email', callback_data="email")
    ip_but = types.InlineKeyboardButton('IP', callback_data="ip")
    fio_but = types.InlineKeyboardButton('ФИО', callback_data="fio")
    
    sub_but = types.InlineKeyboardButton('Подписка', callback_data="sub")
    
    markup.add(phone_but, Us_but, email_but, ip_but, sub_but)
    bot.send_message(message.chat.id,

f'''

Добро пожаловать в MindLock!
Подписка: {'Активнa' if subscription else "Не активна"}

Возможности:
''', reply_markup=markup)

@bot.message_handler(commands=['bm'])
def bomber(message):
    global subscription
    
    if message.chat.id in data:
        subscription = True
    
    
    if subscription:
        handle_bomb(bot, message)
    else:
        bot.send_message(message.chat.id, "Функция доступна с подпиской.")


@bot.callback_query_handler(func=lambda call: True)
def buttons(call):
    try:
        global sent, subscription
        if call.message.chat.id in data:
            subscription = True
            
        if call.data == 'Телефон':
            sent = bot.send_message(call.message.chat.id, "Введите номер телефона:")
            bot.register_next_step_handler(call.message, phone)
            return
        if call.data == 'username':
            sent = bot.send_message(call.message.chat.id, "Введите юзернейм:")
            bot.register_next_step_handler(call.message, username)
            return
        if call.data == 'email':
            sent = bot.send_message(call.message.chat.id, "Введите почту:")
            bot.register_next_step_handler(call.message, email)
            return
        if call.data == 'sub':
            sub_info = "Возможности подписки:\n"
            sub_info += "- Бомбер /bm [телефон] [количество]\n"
            sub_info += "- Поиск по IP\n"
            sub_info += "По поводу покупки писать: @Doz_09\n"
            
            bot.send_message(call.message.chat.id, sub_info)
            return
        if call.data == 'fio' and subscription:
            sent = bot.send_message(call.message.chat.id, "Введите ФИО:")
            bot.register_next_step_handler(sent, fio)
            return
        if call.data == 'ip' and subscription:
            sent = bot.send_message(call.message.chat.id, "Введите IP:")
            bot.register_next_step_handler(sent, send_ip)
            return
        else:
            bot.send_message(call.message.chat.id, "Функция доступна с подпиской.")
            return
        
    except Exception as e:
        print(e)
        bot.send_message(message.chat.id, "Ошибка подключения попробуйте еще")

def send_ip(message):
    global sent
    try:
        ip = message.text.strip("@")
        bot.delete_message(message.chat.id, sent.message_id)
        bot.delete_message(message.chat.id, message.message_id)
        search_ip(bot, message, ip)
    except Exception as e:
        pass

def fio(message):
    global sent
    try:
        bot.delete_message(message.chat.id, sent.message_id)
        bot.delete_message(message.chat.id, message.message_id)
        fio = message.text.strip("@")
        search(bot, message, fio)
    except Exception as e:
        pass


def phone(message):
    global sent
    try:
        bot.delete_message(message.chat.id, sent.message_id)
        bot.delete_message(message.chat.id, message.message_id)
        num_info(bot, message)
    except Exception as e:
        pass
    
def username(message):
    global sent
    try:
        bot.delete_message(message.chat.id, sent.message_id)
        bot.delete_message(message.chat.id, message.message_id)
        search_username(bot, message)
    except Exception as e:
        pass
def email(message):
    global sent
    try:
        bot.delete_message(message.chat.id, sent.message_id)
        bot.delete_message(message.chat.id, message.message_id)
        email_checker(bot, message)
    except Exception as e:
        pass
    
print('Starting complete')
while True:
    try:
        bot.polling(none_stop=True)
    except Exception as e:
        print(e)
