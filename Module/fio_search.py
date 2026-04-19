import pandas as pd
import os, sys
import pickle
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
import asyncio
from functools import lru_cache
import io
from datetime import datetime

CACHE_DIR = "cache"
DATABASES = {
    "Сбербанк,_МИР_Свердловская_область.xlsx": "СберБанк Свердловская область",
    "Сбербанк, МИР - (Тверь).xlsx": "СберБанк Тверь",
    "База_Альфа_Банк.xlsx": "Альфа Банк",
    "База_сбера.xlsx": "Сбербанк"
}

COLUMNS = {
    "Сбербанк,_МИР_Свердловская_область.xlsx": {"ФИО": "ФИО", "Дата рождения": "Дата рождения", "Мобильный телефон": "Телефон", "Адрес регистрации": "Адрес"},
    "Сбербанк, МИР - (Тверь).xlsx": {"ФИО": "ФИО", "Дата рождения": "Дата рождения", "Мобильный телефон": "Телефон", "Адрес регистрации": "Адрес"},
    "База_Альфа_Банк.xlsx": {"ФИО": "ФИО", "Дом. телефон": "Телефон", "Факт. адрес": "Адрес"},
    "База_сбера.xlsx": {"ФИО": "ФИО", "Дата рождения держателя": "Дата рождения", "Паспорт": "Паспорт", "Адрес работы": "Адрес работы"}
}

SESSION = {}
SEARCH_CACHE = {}
CACHE_LOCK = threading.Lock()
MAX_CACHE_SIZE = 100

def _load_one(filename, display_name):
    cache_path = os.path.join(CACHE_DIR, filename + ".pkl")
    if os.path.exists(cache_path):
        try:
            with open(cache_path, "rb") as f:
                data = pickle.load(f)
            if isinstance(data, dict) and "df" in data and "concat" in data:
                return {
                    "data": data["df"], 
                    "concat": data["concat"],
                    "name": display_name, 
                    "columns": COLUMNS.get(filename, {})
                }, None
            elif isinstance(data, pd.DataFrame):
                if "__concat__" not in data.columns:
                    concat_col = data.astype(str).agg(" ".join, axis=1).str.lower()
                else:
                    concat_col = data["__concat__"]
                return {
                    "data": data, 
                    "concat": concat_col,
                    "name": display_name, 
                    "columns": COLUMNS.get(filename, {})
                }, None
        except Exception as e:
            print(f"[ERROR] Ошибка чтения кеша {filename}: {e}")

    if not os.path.exists(filename):
        return None, f"[ERROR] Файл не найден: {filename}"
    
    try:
        df = pd.read_excel(filename, engine='openpyxl')
        concat_col = df.astype(str).agg(" ".join, axis=1).str.lower()
        
        os.makedirs(CACHE_DIR, exist_ok=True)
        with open(cache_path, "wb") as f:
            pickle.dump({"df": df, "concat": concat_col}, f, protocol=pickle.HIGHEST_PROTOCOL)
        
        return {
            "data": df, 
            "concat": concat_col,
            "name": display_name, 
            "columns": COLUMNS.get(filename, {})
        }, None
    except Exception as e:
        return None, f"[ERROR] Ошибка загрузки {filename}: {e}"


async def init_session():
    global SESSION
    sys.path.append(os.path.join(os.path.dirname(__file__), 'Module'))
    if SESSION:
        return SESSION

    loop = asyncio.get_event_loop()
    with ThreadPoolExecutor(max_workers=12) as executor:
        tasks = [
            loop.run_in_executor(executor, _load_one, f, n)
            for f, n in DATABASES.items()
        ]
        for task in asyncio.as_completed(tasks):
            result, error = await task
            if result:
                SESSION[result['name']] = result
            elif error:
                print(error)
    return SESSION


def reload_session():
    global SESSION, SEARCH_CACHE
    SESSION.clear()
    with CACHE_LOCK:
        SEARCH_CACHE.clear()
    return init_session()


def _search_one_db(info, query_lower):
    try:
        name = info["name"]
        cols = info.get("columns", {})
        
        mask = info["concat"].str.contains(query_lower, na=False, regex=False)
        found = info["data"][mask]

        if found.empty:
            return 0, []
        
        records = []
        for idx, row in found.iterrows():
            record = {"source": name, "data": {}}
            for key, title in cols.items():
                val = row.get(key)
                if pd.notna(val):
                    record["data"][title] = str(val)
            records.append(record)
        
        return len(found), records
    except Exception as e:
        print(f"[ERROR] Ошибка в базе {info.get('name')}: {e}")
        return 0, []


def generate_html_report(query, total_found, all_records, timestamp, search_id):
    sources_found = len(set(r['source'] for r in all_records))
    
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
                    <span class="param-value">{query}</span>
                </div>
                <div class="search-param">
                    <span class="param-label">Найдено записей:</span>
                    <span class="param-value">{total_found}</span>
                </div>
                <div class="search-param">
                    <span class="param-label">Источников:</span>
                    <span class="param-value">{sources_found}</span>
                </div>
                <div class="search-param">
                    <span class="param-label">Дата поиска:</span>
                    <span class="param-value">{timestamp}</span>
                </div>
                <div class="search-param">
                    <span class="param-label">ID Запроса:</span>
                    <span class="param-value">#{search_id}</span>
                </div>
            </div>
"""
    
    if all_records:
        grouped = {}
        for record in all_records:
            source = record['source']
            if source not in grouped:
                grouped[source] = []
            grouped[source].append(record['data'])
        
        for source, records in grouped.items():
            html += f"""
            <div class="results-section">
                <div class="section-header">{source}</div>
"""
            for record_data in records:
                html += """
                <div class="data-block">
                    <div class="data-row">
                        <span class="data-label">Статус:</span>
                        <span class="data-value"><span class="status-badge">Найдено</span></span>
                    </div>
"""
                for label, value in record_data.items():
                    html += f"""
                    <div class="data-row">
                        <span class="data-label">{label}:</span>
                        <span class="data-value">{value}</span>
                    </div>
"""
                html += """
                </div>
"""
            html += """
            </div>
"""
    else:
        html += """
            <div class="no-results">
                <h3>Данные не найдены</h3>
                <p style="margin-top: 10px;">По указанному запросу информации не найдено</p>
            </div>
"""
    
    html += f"""
            <div class="timestamp">
                Отчет сгенерирован: {timestamp}
            </div>
        </div>
        <div class="footer">
            <p>MindLock OSINT System v1.7</p>
            <p>Конфиденциально - Только для авторизованного использования</p>
            <p style="margin-top: 10px; font-size: 10px;">Все данные из открытых источников</p>
        </div>
    </div>
</body>
</html>
"""
    return html


def _search_worker(bot, sent_message, query):
    try:
        if not SESSION:
            bot.edit_message_text(
                chat_id=sent_message.chat.id, 
                message_id=sent_message.message_id,
                text="Сессия не инициализирована! Запусти init_session()"
            )
            return

        query = str(query).strip()
        if not query:
            bot.edit_message_text(
                chat_id=sent_message.chat.id, 
                message_id=sent_message.message_id,
                text="Введите запрос для поиска."
            )
            return

        query_lower = query.lower()
        
        with CACHE_LOCK:
            if query_lower in SEARCH_CACHE:
                total_found, all_records = SEARCH_CACHE[query_lower]
                _send_results(bot, sent_message, query, total_found, all_records)
                return

        all_records = []
        total_found = 0
        
        with ThreadPoolExecutor(max_workers=8) as executor:
            futures = {
                executor.submit(_search_one_db, info, query_lower): name 
                for name, info in SESSION.items()
            }
            for future in as_completed(futures):
                try:
                    count, records = future.result()
                    if count:
                        total_found += count
                        all_records.extend(records)
                except Exception as e:
                    print(f"[ERROR] Ошибка поиска: {e}")

        if total_found == 0:
            bot.edit_message_text(
                chat_id=sent_message.chat.id, 
                message_id=sent_message.message_id,
                text=f"По запросу «{query}» ничего не найдено."
            )
            return
        
        with CACHE_LOCK:
            if len(SEARCH_CACHE) >= MAX_CACHE_SIZE:
                SEARCH_CACHE.pop(next(iter(SEARCH_CACHE)))
            SEARCH_CACHE[query_lower] = (total_found, all_records)
        
        _send_results(bot, sent_message, query, total_found, all_records)
        
    except Exception as e:
        print(f"[ERROR] Критическая ошибка: {e}")
        try:
            bot.edit_message_text(
                chat_id=sent_message.chat.id, 
                message_id=sent_message.message_id,
                text=f"Ошибка поиска: {e}"
            )
        except:
            pass


def _send_results(bot, sent_message, query, total_found, all_records):
    timestamp = datetime.now().strftime('%d.%m.%Y - %H:%M:%S')
    search_id = f"OS-{datetime.now().strftime('%d%M%S')}"
    
    html_content = generate_html_report(query, total_found, all_records, timestamp, search_id)
    
    filename = f"{query[:30]}.html"
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    summary = f"""Результаты поиска MindLock:

Запрос: {query}
Найдено записей: {total_found}
ID Отчета: {search_id}
Время: {timestamp}
"""
    
    bot.delete_message(sent_message.chat.id, sent_message.message_id)
    
    with open(filename, 'rb') as file:
        bot.send_document(
            sent_message.chat.id,
            file,
            caption=summary
        )
    
    os.remove(filename)


def search(bot, message, query):
    sent = bot.send_message(message.chat.id, "Поиск...")
    t = threading.Thread(target=_search_worker, args=(bot, sent, query), daemon=True)
    t.start()
    return
