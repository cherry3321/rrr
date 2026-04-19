from telethon.sync import TelegramClient
import telebot, asyncio
import vk_api, requests
from vk_api.exceptions import ApiError
from datetime import datetime
import os

HASH = '7f5941da73adf6125e8e27bce4338850'
ID = 26492958
Token = 'vk1.a.B6bwVPRgHZPIZ8NXoxoioxPaSjLMB14-HOassi_-4SojLikndj0dqO-nZP79E2gwXfDvP8m4AOSRFGqorXqcXnbEGEU85aXStK7V_di3o9jNkVva3o56Jk6yb6hqCQf9mMeJ3BP4OZ5HDMAziG8ZLHX7rPFR9Fv6ub0Mb4Nd8Y_V3DvsfnKSaHTFTKjDKnJR_8ZEwU0dUR6Oosh5sFqJqQ'

tg_name = None

search_results = {
    'telegram': None,
    'vk': None,
    'query': '',
    'timestamp': '',
    'search_id': ''
}

def generate_html_report(results):
    sources_found = 0
    if results['telegram']: sources_found += 1
    if results['vk']: sources_found += 1
    if results['name']: sources_found += 1
    
    html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MindLock OSINT Report</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            background: linear-gradient(135deg, #0a0a0a 0%, #1a1a1a 100%);
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            color: #e0e0e0;
            padding: 14px;
            min-height: 100vh;
        }}
        .container {{
            max-width: 1000px;
            margin: 0 auto;
            background: #121212;
            border-radius: 15px;
            box-shadow: 0 10px 40px rgba(255, 140, 0, 0.2);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(135deg, #ff8c00 0%, #ff6500 100%);
            padding: 20px;
            text-align: center;
            position: relative;
            overflow: hidden;
        }}
        .header::before {{
            content: '';
            position: absolute;
            top: -50%;
            left: -50%;
            width: 200%;
            height: 200%;
            background: repeating-linear-gradient(45deg, transparent, transparent 10px, rgba(255, 255, 255, 0.05) 10px, rgba(255, 255, 255, 0.05) 20px);
            animation: slide 20s linear infinite;
        }}
        @keyframes slide {{
            0% {{ transform: translate(0, 0); }}
            100% {{ transform: translate(50px, 50px); }}
        }}
        .logo {{
            font-size: 26px;
            font-weight: bold;
            color: #000;
            text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
            position: relative;
            z-index: 1;
            letter-spacing: 2px;
        }}
        .subtitle {{
            font-size: 14px;
            color: #000;
            margin-top: 5px;
            position: relative;
            z-index: 1;
            opacity: 0.8;
        }}
        .content {{ padding: 15px; }}
        .search-info {{
            background: #1a1a1a;
            border-left: 4px solid #ff8c00;
            padding: 15px;
            margin-bottom: 25px;
            border-radius: 8px;
        }}
        .search-info h2 {{
            color: #ff8c00;
            font-size: 20px;
            margin-bottom: 15px;
        }}
        .search-param {{
            display: flex;
            padding: 10px 0;
            border-bottom: 1px solid #2a2a2a;
        }}
        .search-param:last-child {{ border-bottom: none; }}
        .param-label {{
            color: #ff8c00;
            font-weight: bold;
            min-width: 150px;
        }}
        .param-value {{ color: #b0b0b0; }}
        .results-section {{ margin-bottom: 25px; }}
        .section-header {{
            background: linear-gradient(90deg, #ff8c00 0%, transparent 100%);
            padding: 15px 20px;
            margin-bottom: 15px;
            border-radius: 8px;
            font-size: 18px;
            font-weight: bold;
            color: #fff;
        }}
        .data-block {{
            background: #1a1a1a;
            padding: 20px;
            margin-bottom: 15px;
            border-radius: 8px;
            border: 1px solid #2a2a2a;
            transition: all 0.3s ease;
        }}
        .data-block:hover {{
            border-color: #ff8c00;
            box-shadow: 0 5px 15px rgba(255, 140, 0, 0.1);
        }}
        .data-row {{
            display: flex;
            padding: 8px 0;
            border-bottom: 1px solid #252525;
        }}
        .data-row:last-child {{ border-bottom: none; }}
        .data-label {{
            color: #ff8c00;
            font-weight: 600;
            min-width: 180px;
            font-size: 14px;
        }}
        .data-value {{
            color: #d0d0d0;
            font-size: 14px;
            word-break: break-word;
        }}
        .status-badge {{
            display: inline-block;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: bold;
            background: rgba(0, 255, 0, 0.2);
            color: #00ff00;
            border: 1px solid #00ff00;
        }}
        .footer {{
            background: #0a0a0a;
            padding: 20px;
            text-align: center;
            color: #666;
            font-size: 12px;
        }}
        .timestamp {{
            color: #888;
            font-size: 12px;
            text-align: right;
            margin-top: 20px;
        }}
        .no-results {{
            background: #1a1a1a;
            padding: 40px;
            text-align: center;
            border-radius: 8px;
            color: #888;
        }}
        
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="logo">MindLock</div>
            <div class="subtitle">OSINT Intelligence Report</div>
        </div>
        <div class="content">
            <div class="search-info">
                <h2>Параметры поиска</h2>
                <div class="search-param">
                    <span class="param-label">Запрос:</span>
                    <span class="param-value">{results['query']}</span>
                </div>
                <div class="search-param">
                    <span class="param-label">Источников: </span>
                    <span class="param-value"> {sources_found}</span>
                </div>
                <div class="search-param">
                    <span class="param-label">Дата поиска:</span>
                    <span class="param-value">{results['timestamp']}</span>
                </div>
                <div class="search-param">
                    <span class="param-label">ID Запроса:</span>
                    <span class="param-value">#{results['search_id']}</span>
                </div>
            </div>
"""
    
    if results['telegram']:
        tg = results['telegram']
        html += """
            <div class="results-section">
                <div class="section-header">Telegram</div>
                <div class="data-block">
                    <div class="data-row">
                        <span class="data-label">Статус:</span>
                        <span class="data-value"><span class="status-badge">Найдено</span></span>
                    </div>
"""
        if tg.get('first_name'):
            html += f"""
                    <div class="data-row">
                        <span class="data-label">Имя:</span>
                        <span class="data-value">{tg['first_name']}</span>
                    </div>
"""
        if tg.get('last_name'):
            html += f"""
                    <div class="data-row">
                        <span class="data-label">Фамилия:</span>
                        <span class="data-value">{tg['last_name']}</span>
                    </div>
"""
        if tg.get('username'):
            html += f"""
                    <div class="data-row">
                        <span class="data-label">Username:</span>
                        <span class="data-value">@{tg['username']}</span>
                    </div>
"""
        if tg.get('id'):
            html += f"""
                    <div class="data-row">
                        <span class="data-label">ID:</span>
                        <span class="data-value">{tg['id']}</span>
                    </div>
"""
        if tg.get('phone'):
            html += f"""
                    <div class="data-row">
                        <span class="data-label">Телефон:</span>
                        <span class="data-value">+{tg['phone']}</span>
                    </div>
"""
        else:
            html += """
                    <div class="data-row">
                        <span class="data-label">Телефон:</span>
                        <span class="data-value">Скрыт</span>
                    </div>
"""
        html += """
                </div>
            </div>
"""
    
    if results['vk']:
        vk = results['vk']
        html += """
            <div class="results-section">
                <div class="section-header">VK</div>
                <div class="data-block">
                    <div class="data-row">
                        <span class="data-label">Статус:</span>
                        <span class="data-value"><span class="status-badge">Найдено</span></span>
                    </div>
"""
        if vk.get('first_name'):
            html += f"""
                    <div class="data-row">
                        <span class="data-label">Имя:</span>
                        <span class="data-value">{vk['first_name']}</span>
                    </div>
"""
        if vk.get('last_name'):
            html += f"""
                    <div class="data-row">
                        <span class="data-label">Фамилия:</span>
                        <span class="data-value">{vk['last_name']}</span>
                    </div>
"""
        if vk.get('id'):
            html += f"""
                    <div class="data-row">
                        <span class="data-label">VK ID:</span>
                        <span class="data-value">id{vk['id']}</span>
                    </div>
"""
        if vk.get('domain'):
            html += f"""
                    <div class="data-row">
                        <span class="data-label">Ссылка:</span>
                        <span class="data-value">vk.com/{vk['domain']}</span>
                    </div>
"""
        if vk.get('city'):
            html += f"""
                    <div class="data-row">
                        <span class="data-label">Город:</span>
                        <span class="data-value">{vk['city']}</span>
                    </div>
"""
        if vk.get('country'):
            html += f"""
                    <div class="data-row">
                        <span class="data-label">Страна:</span>
                        <span class="data-value">{vk['country']}</span>
                    </div>
"""
        if vk.get('bdate'):
            html += f"""
                    <div class="data-row">
                        <span class="data-label">Дата рождения:</span>
                        <span class="data-value">{vk['bdate']}</span>
                    </div>
"""
        if vk.get('mobile_phone'):
            html += f"""
                    <div class="data-row">
                        <span class="data-label">Телефон:</span>
                        <span class="data-value">+{vk['mobile_phone']}</span>
                    </div>
"""
        html += """
                </div>
            </div>
"""
    if results['name']:
        vk_name = results['name']
        html += """
            <div class="results-section">
                <div class="section-header">VK</div>
                <div class="data-block">
                    <div class="data-row">
                        <span class="data-label">Статус:</span>
                        <span class="data-value"><span class="status-badge">Найдено</span></span>
                    </div>
"""
        if vk_name.get('first_name'):
            html += f"""
                    <div class="data-row">
                        <span class="data-label">Имя:</span>
                        <span class="data-value">{vk_name['first_name']}</span>
                    </div>
"""
        if vk_name.get('last_name'):
            html += f"""
                    <div class="data-row">
                        <span class="data-label">Фамилия:</span>
                        <span class="data-value">{vk_name['last_name']}</span>
                    </div>
"""
        if vk_name.get('id'):
            html += f"""
                    <div class="data-row">
                        <span class="data-label">VK ID:</span>
                        <span class="data-value">id{vk_name['id']}</span>
                    </div>
"""
        if vk_name.get('domain'):
            html += f"""
                    <div class="data-row">
                        <span class="data-label">Ссылка:</span>
                        <span class="data-value">vk.com/{vk_name['domain']}</span>
                    </div>
"""
        if vk_name.get('city'):
            html += f"""
                    <div class="data-row">
                        <span class="data-label">Город:</span>
                        <span class="data-value">{vk_name['city']}</span>
                    </div>
"""
        if vk_name.get('country'):
            html += f"""
                    <div class="data-row">
                        <span class="data-label">Страна:</span>
                        <span class="data-value">{vk_name['country']}</span>
                    </div>
"""
        if vk_name.get('bdate'):
            html += f"""
                    <div class="data-row">
                        <span class="data-label">Дата рождения:</span>
                        <span class="data-value">{vk_name['bdate']}</span>
                    </div>
"""
        if vk_name.get('mobile_phone'):
            html += f"""
                    <div class="data-row">
                        <span class="data-label">Телефон:</span>
                        <span class="data-value">+{vk_name['mobile_phone']}</span>
                    </div>
"""
        html += """
                </div>
            </div>
"""
    
    if sources_found == 0:
        html += """
            <div class="no-results">
                <h3>Данные не найдены</h3>
                <p style="margin-top: 10px;">По указанному запросу информации не найдено</p>
            </div>
"""
    
    html += f"""
            <div class="timestamp">
                Отчет сгенерирован: {results['timestamp']}
            </div>
        </div>
        <div class="footer">
            <p>MindLock OSINT System v1.7</p>
            <p>Конфиденциально - Только для авторизорованного использования</p>
            <p style="margin-top: 10px; font-size: 10px;">Все данные из открытых источников</p>
        </div>
    </div>
</body>
</html>
"""
    return html


def vk(bot, message, username):
    try:
        query = username.strip('@')
        
        sess = requests.Session()
        sess.proxies = {'SOCKS5': '24.37.120.42:1080'}
        
        session = vk_api.VkApi(token=Token, session=sess)
        vk_sess = session.get_api()
        
        users = vk_sess.users.get(
            user_ids=[query],
            fields='first_name,last_name,sex,contacts,city,country,bdate,contacts,mobile_phone,domain'
        )
        
        if not users:
            return None
            
        user = users[0]
        
        result = {
            'first_name': user.get('first_name'),
            'last_name': user.get('last_name'),
            'id': user.get('id'),
            'domain': user.get('domain', f"id{user.get('id')}"),
        }
        
        if 'city' in user:
            result['city'] = user['city']['title']
        if 'country' in user:
            result['country'] = user['country']['title']
        if 'bdate' in user:
            result['bdate'] = user['bdate']
        if 'mobile_phone' in user and user['mobile_phone']:
            result['mobile_phone'] = user['mobile_phone']
            
        return result
        
    except ApiError as e:
        print(f'VK API Error: {e}')
        return None
    except Exception as e:
        print(f'VK Error: {e}')
        return None

def name_search(bot, message, name):
    try:
        query = name.strip('@')
        
        sess = requests.Session()
        sess.proxies = {'SOCKS5': '24.37.120.42:1080'}
        
        session = vk_api.VkApi(token=Token, session=sess)
        vk_sess = session.get_api()
        
        users = vk_sess.users.search(
            count=1,
            q=query,
            fields='first_name,last_name,sex,contacts,city,country,bdate,contacts,mobile_phone,domain'
        )
        
        if not users.get('items'):
            return None
        
        user = users['items'][0]  
        
        result = {
            'first_name': user.get('first_name'),
            'last_name': user.get('last_name'),
            'id': user.get('id'),
            'domain': user.get('domain', f"id{user.get('id')}"),
        }
        
        if 'city' in user:
            result['city'] = user['city']['title']
        if 'country' in user:
            result['country'] = user['country']['title']
        if 'bdate' in user:
            result['bdate'] = user['bdate']
        if 'mobile_phone' in user and user['mobile_phone']:
            result['mobile_phone'] = user['mobile_phone']
            
        return result
        
    except ApiError as e:
        print(f'VK API Error: {e}')
        return None
    except Exception as e:
        print(f'VK Error: {e}')
        return None



def search_tg(bot, message, users):
    global tg_name
    try:
        text = users.text.strip()
        username = text.replace('@', '')
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        result = None
        
        with TelegramClient('session', ID, HASH) as client:
            us = client.get_entity(username)
            result = {
                'first_name': us.first_name or '',
                'last_name': us.last_name or '',
                'username': us.username,
                'id': us.id,
            }
            
            tg_name = us.first_name
        try:
            with TelegramClient('phone_session', ID, HASH) as client:
                us = client.get_entity(username)
                if us.phone:
                    result['phone'] = us.phone
        except:
            pass
        
        return result
        
    except Exception as e:
        print(f'Telegram Error: {e}')
        return None
    finally:
        if 'loop' in locals():
            loop.close()


def search_username(bot, message):
    global tg_name
    try:
        tg_name = None
        sent = bot.send_message(message.chat.id, 'Поиск...')
        
        username = message.text.strip()

        results = {
            'telegram': None,
            'vk': None,
            'name': None,
            'query': username,
            'timestamp': datetime.now().strftime('%d.%m.%Y - %H:%M:%S'),
            'search_id': f"OS-{datetime.now().strftime('%d%M%S')}"
        }
        
        bot.edit_message_text(
            chat_id=sent.chat.id,
            message_id=sent.message_id,
            text='Поиск в Telegram...'
        )
        tg_data = search_tg(bot, message, message)
        if tg_data:
            results['telegram'] = tg_data
        bot.edit_message_text(
            chat_id=sent.chat.id,
            message_id=sent.message_id,
            text='Поиск в VK...'
        )
        vk_data = vk(bot, message, username)
        if vk_data:
            results['vk'] = vk_data
                
        name_data = name_search(bot, message, tg_name)
        if name_data:
            results['name'] = name_data
        
        sources_found = sum([
            1 if results['telegram'] else 0,
            1 if results['vk'] else 0,
            1 if results['name'] else 0
        ])
        if sources_found == 0:
            bot.delete_message(sent.chat.id, sent.message_id)
            bot.send_message(
                message.chat.id,
                f"По вашему запросу '{username}' ничего не найдено"
            )
            return
        html_content = generate_html_report(results)
        
        filename = f"{username}.html"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html_content)
            
        summary = f"""Результаты поиска MindLock:

Запрос: {username}
Найдено источников: {sources_found}
ID Отчета: {results['search_id']}
Время: {results['timestamp']}

"""
        
        bot.delete_message(sent.chat.id, sent.message_id)
        
        with open(filename, 'rb') as file:
            bot.send_document(
                message.chat.id,
                file,
                caption=summary
            )
        
        os.remove(filename)
        
    except Exception as e:
        print(f'Error: {e}')
        bot.edit_message_text(
            chat_id=sent.chat.id,
            message_id=sent.message_id,
            text=f'Ошибка в поиске: {str(e)}'
        )

