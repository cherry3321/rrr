import requests
from datetime import datetime

def get_ip_info(ip_address):
    """
    Получает информацию об IP адресе через API
    """
    try:
        response = requests.get(f'http://ip-api.com/json/{ip_address}?fields=66846719', timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            
            if data.get('status') == 'success':
                return {
                    'ip': ip_address,
                    'country': data.get('country', 'Неизвестно'),
                    'country_code': data.get('countryCode', 'N/A'),
                    'region': data.get('regionName', 'Неизвестно'),
                    'city': data.get('city', 'Неизвестно'),
                    'zip': data.get('zip', 'N/A'),
                    'lat': data.get('lat', 'N/A'),
                    'lon': data.get('lon', 'N/A'),
                    'timezone': data.get('timezone', 'N/A'),
                    'isp': data.get('isp', 'Неизвестно'),
                    'org': data.get('org', 'Неизвестно'),
                    'as': data.get('as', 'N/A'),
                    'mobile': data.get('mobile', False),
                    'proxy': data.get('proxy', False),
                    'hosting': data.get('hosting', False)
                }
            else:
                return None
        else:
            return None
            
    except Exception as e:
        print(f'IP API Error: {e}')
        return None


def format_ip_message(ip_data):
    """
    Форматирует информацию об IP в сообщение
    """
    if not ip_data:
        return "Не удалось получить информацию об IP адресе"
    
    warnings = []
    if ip_data['proxy']:
        warnings.append("Proxy")
    if ip_data['hosting']:
        warnings.append("Hosting")
    if ip_data['mobile']:
        warnings.append("Mobile")
    
    warning_text = ", ".join(warnings) if warnings else "Обычный IP"
    
    message = f"""Информация об IP адресе
{'=' * 37}

IP: {ip_data['ip']}

Геолокация:
{'=' * 37}
Страна: {ip_data['country']} ({ip_data['country_code']})
Регион: {ip_data['region']}
Город: {ip_data['city']}
Индекс: {ip_data['zip']}
Координаты: {ip_data['lat']}, {ip_data['lon']}
Часовой пояс: {ip_data['timezone']}

Провайдер:
{'=' * 37}
ISP: {ip_data['isp']}
Организация: {ip_data['org']}
AS: {ip_data['as']}

Статус:
{'=' * 37}
{warning_text}

Время проверки: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}
"""
    
    return message


def search_ip(bot, message, ip_address):
    """
    Основная функция для поиска информации об IP
    """
    try:
        sent = bot.send_message(message.chat.id, 'Поиск информации об IP...')
        
        ip_data = get_ip_info(ip_address)
        
        if ip_data:
            result_message = format_ip_message(ip_data)
            
            bot.edit_message_text(
                chat_id=sent.chat.id,
                message_id=sent.message_id,
                text=result_message
            )
        else:
            bot.edit_message_text(
                chat_id=sent.chat.id,
                message_id=sent.message_id,
                text=f"Не удалось получить информацию об IP: {ip_address}\n\nПроверьте правильность адреса."
            )
            
    except Exception as e:
        print(f'Error in search_ip: {e}')
        bot.send_message(
            message.chat.id,
            f'Ошибка при поиске: {str(e)}'
        )
