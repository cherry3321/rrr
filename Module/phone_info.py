import phonenumbers, time, sys, os, json, telebot
import vk_api
from vk_api.exceptions import ApiError

from phonenumbers import geocoder
from phonenumbers import carrier

from telethon.sync import TelegramClient
from telebot import types
import telebot, asyncio

from bs4 import BeautifulSoup
import requests



HASH = '7f5941da73adf6125e8e27bce4338850'
ID = 26492958
Token = 'vk1.a.B6bwVPRgHZPIZ8NXoxoioxPaSjLMB14-HOassi_-4SojLikndj0dqO-nZP79E2gwXfDvP8m4AOSRFGqorXqcXnbEGEU85aXStK7V_di3o9jNkVva3o56Jk6yb6hqCQf9mMeJ3BP4OZ5HDMAziG8ZLHX7rPFR9Fv6ub0Mb4Nd8Y_V3DvsfnKSaHTFTKjDKnJR_8ZEwU0dUR6Oosh5sFqJqQ'

user = None
vk_name = None
usernam = None
num = None
info = None
name = None

def tg_search(bot, message, number):
    global info, num, usernam, vk_name, name, user
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        with TelegramClient('tg_session', ID, HASH) as client:
            user = client.get_entity(num)
            info += f"Telegram - @{user.username} [<code>{user.id}</code>]\n\n"

            if user:
                usernam = user.username
                name = user.first_name
            
    except ValueError as e:
        print(e)
    except Exception as e:
        print(f'Ошибка {e}')
        
    finally:
            if 'loop' in locals():
                loop.close()

def vk(bot, message, user):
    global info, vk_name
    try:
        query = user

        sess = requests.Session()
        sess.proxies = {
            'SOCKS5': '24.37.120.42:1080'
            }
        
        session = vk_api.VkApi(token=Token, session=sess)
        vk = session.get_api()

        users = vk.users.get(
            user_ids=[query],
            fields='first_name,last_name,sex,contacts,city,country,bdate,contacts,mobile_phone'
            )
        if not users:
            pass
            return
        user = users[0]
        
        info += f"Вконтакте - vk.com/{user.get('domain', 'id' + str(user['id']))}\n"
        vk_name = user['first_name']
    except ApiError as e:
        print(f'Ошибка VK Api {e}')
    except Exception as e:
        print(f'Ошибка {e}')
                    
def num_info(bot, message):
    global info, token, num, vk_name, name, user
    try:
        sent = bot.send_message(message.chat.id, 'Поиск..')
        
        info = "Результаты поиска MindLock:\n\n"
        clean_num = message.text.strip("+")
        number = f'+{clean_num}'
        
        num = phonenumbers.parse(number, 'ru')
        regs = geocoder.description_for_number(num, 'ru')
        carriers = carrier.name_for_number(num, 'en')

        response = requests.get(f'https://www.spravportal.ru/services/who-calls/num/{clean_num}')

        soup = BeautifulSoup(response.text, 'lxml')
        info += f"Номер: +{clean_num}\n"

        try:
            
            reg = soup.find('div', class_='col-sm-9 col-xs-8')
            region = reg.find('strong').get_text(strip=True)
            info += f'Регион: {region}\n'
            
        except Exception:
            info += f'Регион: {regs}\n'

        try:
            if carriers:
                info += f'Оператор: {carriers}\n\n'
            else:
                info += '\n'
        except Exception as e:    
            pass
        
        num = number.strip('+')
        number = f'+{num}'

        links = types.InlineKeyboardMarkup(row_width=2)
        
        wth_but = types.InlineKeyboardButton(text='WhatsApp', url=f'https://wa.me/{number}')
        tg_but = types.InlineKeyboardButton(text='Telegram', url=f'https://t.me/{number}')
        
        links.add(tg_but, wth_but)

        tg_search(bot, message, number)
        if user:
            vk(bot, message, usernam)
            vk(bot, message, name)
        else:
            vk(bot, message, number)
            tg_search(bot, message, vk_name)
        
        info += '\n'
        info += 'Дополнительные источники:\n'
        info += f'SMSC - https://smsc.ru/testhlr/?phone={num}\n'
        info += f'Sync.Me - https://sync.me/search/?number={num}\n'
        
        bot.edit_message_text(
            chat_id=sent.chat.id,
            message_id=sent.message_id,
            parse_mode="HTML",
            text=info,
            reply_markup=links,
            disable_web_page_preview=True
            )
    
    except Exception as e:
        print(f'Ошибка {e}')
        bot.reply_to(message, info, disable_web_page_preview=True)
        
        
        

                        
        

