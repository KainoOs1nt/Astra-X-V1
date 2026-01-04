from pystyle import Colors, Colorate, Write, System
import os
import time

from modules.phone_analyzer import analyze_phone
from modules.company_searcher import search_company
from modules.inn_searcher import search_inn, clean_results
from modules.ip_analyzer import analyze_ip
from modules.leak_searcher import search_leak
from utils.tree_printer import print_tree

System.Title("AstraX v1.0 (beta)| coder: @vksmitov")
System.Size(120, 40)


banner = r"""
  
 ▄▄▄        ██████ ▄▄▄█████▓ ██▀███   ▄▄▄         ▒██   ██▒
▒████▄    ▒██    ▒ ▓  ██▒ ▓▒▓██ ▒ ██▒▒████▄       ▒▒ █ █ ▒░
▒██  ▀█▄  ░ ▓██▄   ▒ ▓██░ ▒░▓██ ░▄█ ▒▒██  ▀█▄     ░░  █   ░
░██▄▄▄▄██   ▒   ██▒░ ▓██▓ ░ ▒██▀▀█▄  ░██▄▄▄▄██     ░ █ █ ▒ 
 ▓█   ▓██▒▒██████▒▒  ▒██▒ ░ ░██▓ ▒██▒ ▓█   ▓██▒   ▒██▒ ▒██▒
 ▒▒   ▓▒█░▒ ▒▓▒ ▒ ░  ▒ ░░   ░ ▒▓ ░▒▓░ ▒▒   ▓▒█░   ▒▒ ░ ░▓ ░
  ▒   ▒▒ ░░ ░▒  ░ ░    ░      ░▒ ░ ▒░  ▒   ▒▒ ░   ░░   ░▒ ░
  ░   ▒   ░  ░  ░    ░        ░░   ░   ░   ▒       ░    ░  
      ░  ░      ░              ░           ░  ░    ░    ░  
                                                           
                                                                                                                        
"""

menu_items = [
    ("1", "Анализ номера телефона"),
    ("2", "Анализ IP-адреса"),
    ("3", "Поиск по нику / username"),
    ("4", "Поиск по наименованию компании"),
    ("5", "Поиск по ИНН / ОГРН"),
    ("6", "LeakOSINT — расширенный поиск (требуется API-ключ)"),
    ("0", "Выход")
]

disclaimer = (
    "ПРЕДУПРЕЖДЕНИЕ:\n"
    "Данное ПО предназначено исключительно для образовательных и исследовательских целей.\n"
    "Автор не несёт ответственности за последствия использования инструмента.\n"
    "Все действия выполняются пользователем на собственное усмотрение и риск."
)

def get_terminal_size():
    try:
        return os.get_terminal_size()
    except OSError:
        return type('Size', (), {'columns': 120, 'lines': 30})()

def center_line(text, width):
   
    left_pad = (width - len(text)) // 2
    return " " * left_pad + text

def build_menu_block():
    width = 78
    lines = []
    lines.append("┌" + "─" * (width - 2) + "┐")
    for key, desc in menu_items:
        content = f"[{key}] {desc}"
        if len(content) > width - 6:
            content = content[:width - 9] + "..."
        padded = content.ljust(width - 4)
        lines.append(f"│ {padded} │")
    lines.append("└" + "─" * (width - 2) + "┘")
    return lines

def build_disclaimer_block():
    lines = disclaimer.split('\n')
    max_len = max(len(line) for line in lines)
    box_width = max_len + 6
    box_width = min(box_width, 80)
    top = "╭" + "─" * (box_width - 2) + "╮"
    bot = "╰" + "─" * (box_width - 2) + "╯"
    result = [top]
    for line in lines:
        padded = line.center(box_width - 4)
        result.append(f"│ {padded} │")
    result.append(bot)
    return result

def show_menu():
    System.Clear()
    ts = get_terminal_size()
    term_width = ts.columns
    term_height = ts.lines

  
    banner_lines = [line.rstrip() for line in banner.splitlines() if line.strip()]
    menu_lines = build_menu_block()
    disclaimer_lines = build_disclaimer_block()

   
    all_lines = []

    
    for line in banner_lines:
        all_lines.append(("banner", line))

   
    subtitle = "AstraX v1.0 (beta)| coder: @vksmitov"
    all_lines.append(("subtitle", subtitle))
    all_lines.append(("empty", ""))

    
    for line in menu_lines:
        all_lines.append(("menu", line))
    all_lines.append(("empty", ""))

    
    for line in disclaimer_lines:
        all_lines.append(("disclaimer", line))
    all_lines.append(("empty", ""))

  
    visual_lines = len([line for t, line in all_lines if t != "empty"]) + all_lines.count(("empty", ""))
    top_pad = max(1, (term_height - visual_lines) // 2)

   
    for _ in range(top_pad):
        print()

   
    for block_type, line in all_lines:
        centered = center_line(line, term_width)
        if block_type == "banner":
            print(Colorate.Horizontal(Colors.purple_to_blue, centered))
        elif block_type == "subtitle":
            print(Colorate.Horizontal(Colors.blue_to_purple, centered))
        elif block_type == "menu":
            print(Colorate.Horizontal(Colors.purple_to_blue, centered))
        elif block_type == "disclaimer":
            print(Colorate.Horizontal(Colors.blue_to_purple, centered))
        elif block_type == "empty":
            print()

    
    print("\n" * 2)
    try:
        choice = Write.Input("  └─► Выберите опцию: ", Colors.purple_to_blue, interval=0.008)
        return choice
    except KeyboardInterrupt:
        print("\n\n  Завершение...")
        time.sleep(0.3)
        exit()

def process_phone():
    phone = input("Введите номер телефона: ").strip()
    if not phone:
        print("Номер не введён")
        return

    cleaned = "".join(filter(str.isdigit, phone))
    if cleaned.startswith("8") and len(cleaned) == 11:
        cleaned = "7" + cleaned[1:]
    if len(cleaned) == 10:
        cleaned = "7" + cleaned
    final = "+" + cleaned

    data = analyze_phone(final)
    print_tree(data, "Результаты анализа номера")

def process_company():
    company_name = input("Введите название компании: ").strip()
    data = search_company(company_name)
    print_tree(data, "Результаты поиска по компании")

def process_inn():
    inn_input = input("Введите ИНН: ").strip()
    if not inn_input.isdigit():
        print("Ошибка: ИНН должен содержать только цифры.")
        return

    data = search_inn(inn_input)
    if data is not None:
        cleaned = clean_results(data)
        print_tree(cleaned, "Результаты поиска по ИНН")
    else:
        print("Не удалось получить результаты.")

def process_ip():
    ip = input("Введите IP-адрес: ").strip()
    if not ip:
        print("IP-адрес не введён")
        return

    data = analyze_ip(ip)
    print_tree(data, "Результаты анализа IP")

def process_leak():
    api_key = input("Введите ваш API-ключ LeakOSINT: ").strip()
    query = input("Введите запрос (например, email, имя, телефон): ").strip()

    if not api_key:
        print("API-ключ не введён.")
        return
    if not query:
        print("Запрос не введён.")
        return

    data = search_leak(api_key, query)
    print_tree(data, "Результаты поиска LeakOSINT")

def main():
    while True:
        choice = show_menu()
        if choice == "1":
            process_phone()
        elif choice == "2":
            process_ip()
        elif choice == "4":
            process_company()
        elif choice == "5":
            process_inn()
        elif choice == "6":
            process_leak()
        elif choice == "0":
            print("\nВыход...")
            break
        else:
            print("\nОпция пока не реализована.")

        input("\nНажмите Enter, чтобы продолжить...")

if __name__ == "__main__":
    main()