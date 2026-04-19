import pandas as pd
import os
import pickle
from concurrent.futures import ThreadPoolExecutor, as_completed

# === НАСТРОЙКИ ===
CACHE_DIR = "cache"

DATABASES = {
    "Сбербанк,_МИР_Свердловская_область.xlsx": "СберБанк Свердловская область",
    "Сбербанк,_МИР_Челябинская_область.xlsx": "СберБанк Челябинская область",
    "Жители_РФ_паспорта_адреса_номера_8701.xlsx": "Жители РФ",
    "База Альфа Банк.xlsx": "Альфа Банк",
    "База_организаций_Украины_12256_строк.xlsx": "База организаций Украины",
    "OLX казахстан.xlsx": "OLX Казахстан",
    "ПриватБанк Украина 2014 (1).xlsx": "ПриватБанк Украина (2014)",
    "baza RF (1).xlsx": "Прописка РФ",
    "ТЕЛЕФОНЫ КАЗАХСТАН.xlsx": "Реестр номеров Казахстан",
    "МСК ГИБДД за июль 2019.xlsx": "МСК ГИБДД (2019)",
    "Казахстан. ВК.xlsx": "ВК Казахстан",
    "sberbank_database.xlsx": "Сбербанк",
    "97.267 тысяч военных РФ.xlsx": "Военнослужащие РФ",
    "клиенты свадебного салона.xlsx": "Клиенты свадебного салона",
    "Украина - Киев - База предприятий 11.2013 (50201).xlsx": "Киев база предприятий (2013)"
}

COLUMNS = {
    "Сбербанк,_МИР_Свердловская_область.xlsx": {"ФИО": "ФИО", "Дата рождения": "Дата рождения", "Мобильный телефон": "Телефон", "Адрес регистрации": "Адрес"},
    "Сбербанк,_МИР_Челябинская_область.xlsx": {"ФИО": "ФИО", "Дата рождения": "Дата рождения", "Мобильный телефон": "Телефон", "Адрес регистрации": "Адрес"},
    "Жители_РФ_паспорта_адреса_номера_8701.xlsx": {"ФИО": "ФИО", "Дата рождения": "Дата рождения", "Домашний телефон": "Телефон", "Место рождения": "Место рождения"},
    "ТЕЛЕФОНЫ КАЗАХСТАН.xlsx": {"фио": "ФИО", "телефон": "Телефон"},
    "МСК ГИБДД за июль 2019.xlsx": {"Имя": "Имя", "Фамилия": "Фамилия", "Отчество": "Отчество", "Дата рождения": "Дата рождения", "Телефон": "Телефон"},
    "Казахстан. ВК.xlsx": {"имя": "Имя", "фамилия": "Фамилия", "отчество": "Отчество", "дата рождения": "Дата рождения", "город": "Город", "вк": "ВК"},
    "ПриватБанк Украина 2014 (1).xlsx": {"Имя": "Имя", "Фамилия": "Фамилия", "Отчество": "Отчество", "Дата рождения": "Дата рождения", "Телефон": "Телефон", "ИНН": "ИНН"},
    "База Альфа Банк.xlsx": {"ФИО": "ФИО", "Дом. телефон": "Телефон", "Факт. адрес": "Адрес"},
    "База_организаций_Украины_12256_строк.xlsx": {"фио": "ФИО", "адрес": "Адрес", "телефон": "Телефон"},
    "97.267 тысяч военных РФ.xlsx": {"Табельный номер": "ФИО", "ДатаРожд": "Дата рождения", "Наименование воинского звания": "Звание"},
    "клиенты свадебного салона.xlsx": {"фи": "ИО", "почта": "Email", "телефон": "Телефон"},
    "baza RF (1).xlsx": {"last_name": "Фамилия", "first_name": "Имя", "middle_name": "Отчество", "mobile_phone": "Телефон"},
    "sberbank_database.xlsx": {"ФИО": "ФИО", "Дата рождения держателя": "Дата рождения", "Паспорт": "Паспорт", "Адрес работы": "Адрес работы"},
    "OLX казахстан.xlsx": {"Контактное лицо": "Имя", "Регион": "Регион", "Район": "Район", "Город": "Город", "Телефон": "Телефон"},
    "Украина - Киев - База предприятий 11.2013 (50201).xlsx": {"Название фирмы": "Название фирмы", "e-mail": "Email", "Почтовый адрес": "Адрес", "Телефоны": "Телефон"}
}

SESSION = {}

# === ФУНКЦИИ ===

def _load_one(filename, display_name):
    """Загружает одну базу из Excel или кеша"""
    cache_path = os.path.join(CACHE_DIR, filename + ".pkl")

    # 1. Если кеш уже есть — грузим из него
    if os.path.exists(cache_path):
        try:
            with open(cache_path, "rb") as f:
                df = pickle.load(f)
            return {"data": df, "name": display_name, "columns": COLUMNS.get(filename, {})}, None
        except Exception as e:
            print(f"[WARN] Ошибка чтения кеша {filename}: {e}")

    # 2. Иначе грузим из Excel и создаём кеш
    if not os.path.exists(filename):
        return None, f"[Файл не найден] {filename}"
    try:
        df = pd.read_excel(filename)
        os.makedirs(CACHE_DIR, exist_ok=True)
        with open(cache_path, "wb") as f:
            pickle.dump(df, f)
        return {"data": df, "name": display_name, "columns": COLUMNS.get(filename, {})}, None
    except Exception as e:
        return None, f"[Ошибка загрузки {filename}] {e}"


def init_session():
    """Создаёт сессию — загружает все базы один раз при старте"""
    global SESSION
    if SESSION:
        print("[INFO] Сессия уже активна.")
        return SESSION

    print("[INFO] Загружаются базы данных...")
    with ThreadPoolExecutor(max_workers=6) as executor:
        futures = {executor.submit(_load_one, f, n): f for f, n in DATABASES.items()}
        for future in as_completed(futures):
            file = futures[future]
            result, error = future.result()
            if result:
                SESSION[file] = result
                print(f"[OK] {file}")
            elif error:
                print(error)
    print(f"[INFO] Загружено баз: {len(SESSION)}")
    return SESSION


def reload_session():
    """Полная перезагрузка баз"""
    global SESSION
    SESSION.clear()
    print("[INFO] Перезагрузка сессии...")
    return init_session()


def search(bot, message, query):
    """Поиск по всем базам"""
    sent = bot.send_message(message.chat.id, f"Поиск... (может занять 1-2 минуты)")
    if not SESSION:
        bot.edit_message_text(chat_id=sent.chat.id, message_id=sent.message_id, text="? Сессия не инициализирована! Запусти init_session()")
        return

    query = str(query).strip()
    if not query:
        bot.send_message(message.chat.id, "Введите запрос для поиска.")
        return

    results_text = ""
    total_found = 0

    for info in SESSION.values():
        df = info["data"]
        name = info["name"]
        cols = info["columns"]

        mask = df.astype(str).apply(lambda x: x.str.contains(query, case=False, na=False)).any(axis=1)
        found = df[mask]

        if found.empty:
            continue

        total_found += len(found)
        results_text += f"\n{name}\n{'='*40}\n"
        for _, row in found.iterrows():
            for key, title in cols.items():
                if key in row and pd.notna(row[key]):
                    results_text += f"• {title}: {row[key]}\n"
            results_text += "-"*30 + "\n"

    if not total_found:
        bot.edit_message_text(chat_id=sent.chat.id, message_id=sent.message_id, text=f"По запросу «{query}» ничего не найдено.")
        print(f"По запросу «{query}» ничего не найдено.")
    else:
        bot.edit_message_text(
            chat_id=sent.chat.id,
            message_id=sent.message_id,
            text=f"Найдено записей: {total_found}\n<blockquote>{results_text}</blockquote>",
            parse_mode="HTML"
        )
        print(f"Найдено записей: {total_found}\n<blockquote>{results_text}</blockquote>")
