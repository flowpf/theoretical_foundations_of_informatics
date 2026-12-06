

valid_statuses = ['новый', 'в обработке', 'выполнен', 'отменён']
valid_parts_count = 6
small_order_limit = 1000
medium_order_limit = 5000
input_file = "orders.txt"
report_file= 'orders_report.txt'

def read_orders(path):
    """Функция для чтения и обработки заказов из файла orders.txt"""   
    orders = []
   
    with open (path, encoding="utf-8") as file:
        
        order = file.read()
        seen_order_ids = set()
        errors = []
        
        for line_number, line in enumerate(order.splitlines(), start=1):
            line = line.strip()
            if not line: #условие для пропуска пустых строк
                continue
            #разбиваем строку на части по разделителю ";"
            parts = line.split(";")
            if len(parts) != valid_parts_count:
                errors.append(f" Строка {line_number} некорректна: количество полей не равно {valid_parts_count}: строка {line}")
                continue
            
            #удаление лишних пробелов в начале и конце каждого поля
            order_id, customer_name, product, quantity, price, status = [part.strip() for part in parts] 
           
            #проверка корректности типов данных и их преобразование 
            try:
                order_id = int(order_id)
            except ValueError:
                errors.append(f" Строка {line_number} некорректна: order_id должно быть целым положительным числом: строка {line}")
                continue
           
            try:    
                quantity = int(quantity)
            except ValueError:
                errors.append(f" Строка {line_number} некорректна: quantity должно быть целым положительным числом: строка {line}")
                continue
            
            try:
                price = float(price)
            except ValueError:
                errors.append(f" Строка {line_number} некорректна: price должно быть положительным числом: строка {line}")
                continue
            
            
         #проверка корректности данных
            if order_id <= 0:
                errors.append(f" Строка {line_number} некорректна: order_id должно быть целым положительным числом: строка {line}")
                continue
            
            if not customer_name:
                errors.append(f" Строка {line_number} некорректна: customer_name не может быть пустым: строка {line}")
                continue
            
            if not product:
                errors.append(f" Строка {line_number} некорректна: product не может быть пустым: строка {line}")
                continue
            
            if quantity <= 0:
                errors.append(f" Строка {line_number} некорректна: quantity должно быть целым положительным числом: строка {line}")
                continue
            
            if price <= 0:
                errors.append(f" Строка {line_number} некорректна: price должно быть положительным числом: строка {line}")
                continue

            status = status.lower()
            if status not in valid_statuses:
                errors.append(f" Строка {line_number} некорректна: неизвестный статус: статус {status}: строка {line} ")
                continue
            
            #проверка на уникальность номера заказа 
            if order_id in seen_order_ids:
                errors.append(f" Строка {line_number} некорректна: номер заказа {order_id} уже существует")
                continue   
            seen_order_ids.add(order_id)
            
            #создание словаря для корректной строки и добавление его в список orders
            orders.append({
                "order_id": order_id,
                "customer_name": customer_name,
                "product": product,
                "quantity": quantity,
                "price": round((price), 2),
                "status": status
            })

    return orders, errors



def order_cost(orders):
    """Возвращает список с вычисленной стоимостью товара и его категорией(по стоимости)"""
    cost_version_list = []
    
    for order in orders:
        
        new_order = order.copy()  # Создаем копию списка заказов, чтобы не изменять исходный список orders
        cost = new_order["quantity"] * new_order["price"]
        new_order["cost"] = round(cost, 2)
        
        # Определение категории стоимости заказа
        if new_order['cost'] < small_order_limit:
            new_order["cost_category"] = "Малый"
        elif small_order_limit <= new_order['cost'] < medium_order_limit:
            new_order["cost_category"] = "Средний"
        else:
            new_order["cost_category"] = "Крупный"
        
        cost_version_list.append(new_order)
    
    return cost_version_list


def income_calculation(orders):
    """Подсчет выручки по выполненным заказам"""
    income = 0
    for order in orders:
    # подсчет выручки, если статус заказа "выполнен"
            if order["status"] == "выполнен":
                income += order["cost"]
    return round(income, 2)
   
def sort_orders_by_cost(orders):
    """Сортировка заказов по убыванию стоимости"""
    sorted_orders = sorted(orders, key=lambda x: (-x["cost"], x["order_id"]))
    return sorted_orders


def sort_orders_by_product_and_customer(orders):
    """Сортировка заказов по категории и имени заказчика"""
    sorted_orders = sorted(orders, key=lambda x: (x["product"], x["customer_name"]))
    return sorted_orders



#Фильтрация заказов
def filter_by_status(orders, status):
    """возвращает заказы с указанным статусом"""
    wanted = status.strip().lower()
    return [order for order in orders if order['status'] == wanted]


def filtered_by_name(orders, name_part):
    """возвращает заказы с указанным именем заказчика"""
    wanted = name_part.strip().lower()
    return [order for order in orders if wanted in order['customer_name'].lower()]


def filtered_by_category(orders, product):
    """возвращает заказы с указанной категорией"""
    wanted = product.strip().lower()
    return [order for order in orders if order['product'].lower() == wanted]


def filter_large_orders(orders):
    """возвращает заказы со стоимостью от 5000"""
    return [order for order in orders if order['cost'] >= medium_order_limit]

def get_unique_products(orders):
    """возвращает уникальные категории заказов в алфавитном порядке"""
    return sorted({order['product'] for order in orders}, key = str.casefold)


def statistics_for_products(orders):
    """Возвращает статистику по заказам (по категориям товаров)"""
    stats = {}
    for product in get_unique_products(orders):
        group = [order for order in orders if order['product'] == product]
        total = round(sum(order['cost'] for order in group), 2)
        stats[product] = {
            'orders': len(group),
            'units': sum(order['quantity'] for order in group),
            'total_cost': total,
            'average_order_cost': round(total / len(group), 2) if group else 0
        }
    return stats


def statistics_for_statuses(orders):
    """возвращает статистику по статусам заказов"""
    stats = {}
    for status in valid_statuses:
        group = [order for order in orders if order['status'] == status]
        stats[status] = {'orders': len(group),}
    return stats


def find_best_customer(orders):
    """возвращает имя покупателя с наибольшей суммой заказов и общую сумму его заказов """
    sums = {}
    for order in orders:
        if order['status']=='выполнен':
            name = order['customer_name']
            sums[name]= sums.get(name, 0)+ order['cost']
    if not sums:
        return [],0
    best_sum = round(max(sums.values()),2)
    best_names = [name for name, total in sums.items() if round(total, 2) == best_sum]
    return best_names, best_sum

       
#ОБЩИЕ ПОКАЗАТЕЛИ
def general_statistics(orders):
    """возвращает общую статистику по заказам"""
    total_orders = len(orders)
    completed_orders = len([order for order in orders if order['status'] == 'выполнен'])
    cancelled_orders = len([order for order in orders if order['status'] == 'отменён'])
    total_cost = round(sum(order['cost'] for order in orders), 2)
    income = income_calculation(orders)
    most_expensive_order = max(orders, key=lambda x: x['cost'], default=None)
    avg_order_cost = sum([order['cost'] for order in orders])/len(orders) if orders else 0 
    best_customer = find_best_customer(orders)

    return {
        'total_orders': total_orders,
        'completed_orders': completed_orders,
        'cancelled_orders': cancelled_orders,
        'total_cost': total_cost,
        'income': income,
        'most_expensive_order': most_expensive_order,
        'avg_order_cost': avg_order_cost,
        'best_customer': best_customer
    }


def format_order(order):
    """Возвращает строку с описанием заказа"""
    return (f'№{order['order_id']}|{order["customer_name"]}|{order["product"]}|{order["quantity"]} шт x {order["price"]:.2f}|=|{order["cost"]:.2f}|{order["cost_category"]}| {order["status"]}')


def build_report(orders,errors):
    """формирует отчет и возвращает его в виде списка строк"""
    stats = general_statistics(orders)
    lines = []

    lines.append(f'1.Количество корректных записей: {len(orders)}')
    lines.append("")
    lines.append(f"2.Количество некорректных записей: {len(errors)}")
    lines.append("")
    lines.append(f"3.Перечень уникальных категорий:")
    for cat in get_unique_products(orders):
        lines.append(cat)
    lines.append("")
    lines.append(f'4.Заказы по убыванию стоимости:')
    for order in sort_orders_by_cost(orders):
        lines.append(format_order(order))
    lines.append("")
    lines.append(f'5.Перечень крупных заказов:')
    for order in filter_large_orders(orders):
        lines.append(format_order(order))
    lines.append("")
    lines.append(f'6.Общие показатели:')
    
    lines.append(f'Всего заказов: {stats['total_orders']}')
    lines.append(f'Количество выполненных заказов: {stats['completed_orders']}')
    lines.append(f'Количество отменённых заказов: {stats['cancelled_orders']}')
    lines.append(f'Общая стоимость всех заказов: {stats['total_cost']:.2f}')
    lines.append(f'Выручка по выполненным заказам: {stats['income']:.2f}')
    
    if stats['avg_order_cost'] is None:
        lines.append('Средняя стоимость заказа: нет данных')
    else:
        lines.append(f'Средняя стоимость заказа: {stats['avg_order_cost']:.2f}')
    
    if stats['most_expensive_order'] is None:
        lines.append("Самый дорогой заказ: нет данных")
    else:
        lines.append(f"Самый дорогой заказ: {format_order(stats['most_expensive_order'])}")
    
    names, best_sum = stats['best_customer']
    if names:
        lines.append(f'Покупатель с наибольшей суммой выполненных заказов: {', '.join(names)} -- {best_sum:.2f}')
    else:
        lines.append("Выручка равна нулю, лучшего покупателя определить невозможно.")

    lines.append("")
    lines.append("7. Статистика по категориям:")
    for product, item in statistics_for_products(orders).items():
        lines.append(f"{product}: заказов {item['orders']}, единиц {item['units']}, "
                 f"сумма {item['total_cost']:.2f}, средняя {item['average_order_cost']:.2f}")

    lines.append("")
    lines.append("8. Статистика по статусам:")
    for status, item in statistics_for_statuses(orders).items():
        lines.append(f"{status}: {item['orders']}")

    lines.append("")
    lines.append(f'9.Список ошибок входных данных:')
    if errors:
        lines.extend(errors)
    else:
        lines.append('Ошибок ввода нет')
    return lines

def save_report(path, lines):
    """Записывает строки в файл репорта"""
    with open(path, "w", encoding="utf-8") as file:
        file.write("\n".join(lines) + "\n")

# save_report("orders_report.txt", build_report(cost_version_list, errors))

MENU_TEXT = """
===== Анализ заказов магазина =====
1. Показать все заказы
2. Показать заказы по убыванию стоимости
3. Показать заказы по категориям
4. Найти заказы по статусу
5. Найти заказы по категории
6. Найти заказы покупателя
7. Показать крупные заказы
8. Показать статистику
9. Сохранить отчёт
0. Завершить программу"""

#Консольное меню
def show_orders(orders, empty_message):
    """Печатает заказы по строке на заказ или сообщение, если список пуст."""
    if not orders:
        print(empty_message)
        return
    for order in orders:
        print(format_order(order))


def show_statistics(orders):
    """Печатает общие показатели, статистику по категориям и по статусам."""
    stats = general_statistics(orders)
    print("Общие показатели:")
    print(f"Всего заказов: {stats['total_orders']}")
    print(f"Выполненных: {stats['completed_orders']}, отменённых: {stats['cancelled_orders']}")
    print(f"Общая стоимость: {stats['total_cost']:.2f}, выручка: {stats['income']:.2f}")
    names, best_sum = stats['best_customer']
    if names:
        print(f"Лучший покупатель: {', '.join(names)} ({best_sum:.2f})")
    else:
        print("Выручка равна нулю, лучшего покупателя определить невозможно.")

    print("\n По категориям:")
    for product, item in statistics_for_products(orders).items():
        print(f"{product}: заказов {item['orders']}, сумма {item['total_cost']:.2f}")

    print("\nПо статусам:")
    for status, item in statistics_for_statuses(orders).items():
        print(f"{status}: {item['orders']}")


def handle_menu_choice(choice, orders, errors):
    """Выполняет выбранный пункт меню. Возвращает False, если нужно выйти."""
    if choice == "0":
        print("Работа завершена.")
        return False
    elif choice == "1":
        show_orders(orders, "Заказов нет.")
    elif choice == "2":
        show_orders(sort_orders_by_cost(orders), "Заказов нет.")
    elif choice == "3":
        show_orders(sort_orders_by_product_and_customer(orders), "Заказов нет.")
    elif choice == "4":
        status = input("Введите статус: ")
        show_orders(filter_by_status(orders, status), "Заказов с таким статусом не найдено.")
    elif choice == "5":
        product = input("Введите категорию: ")
        show_orders(filtered_by_category(orders, product), "Заказов такой категории не найдено.")
    elif choice == "6":
        name = input("Введите имя покупателя (или его часть): ")
        if not name.strip():
            print("Пустой запрос.")
        else:
            show_orders(filtered_by_name(orders, name), "Заказов этого покупателя не найдено.")
    elif choice == "7":
        show_orders(sort_orders_by_cost(filter_large_orders(orders)), "Крупных заказов нет.")
    elif choice == "8":
        show_statistics(orders)
    elif choice == "9":
        save_report(report_file, build_report(orders, errors))
        print("Отчёт сохранён в файл orders_report.txt.")
    else:
        print("Неизвестный пункт меню. Введите число от 0 до 9.")
    return True


def run_menu(orders, errors):
    """Показывает меню в цикле, пока пользователь не выберет выход."""
    running = True
    while running:
        print(MENU_TEXT)
        choice = input("Ваш выбор: ").strip()
        running = handle_menu_choice(choice, orders, errors)

#обработка ошибки наличия файла
def main():
    """Загружает данные и запускает меню."""
    run_tests()
    print('Автоматические проверки выполнены')
    try:
        table, errors = read_orders(input_file)
    except FileNotFoundError:
        print("Ошибка: файл orders.txt не найден.")
        return
    orders = order_cost(table)
    run_menu(orders, errors)

def make_raw_orders():
    """Возвращает тестовые заказы без стоимости."""
    return [
        {"order_id": 1, "customer_name": "Иванов Иван", "product": "Книги", "quantity": 2, "price": 750.5, "status": "выполнен"},
        {"order_id": 2, "customer_name": "Петрова Анна", "product": "Электроника", "quantity": 1, "price": 5000.0, "status": "выполнен"},
        {"order_id": 3, "customer_name": "Сидоров Олег", "product": "Книги", "quantity": 1, "price": 1000.0, "status": "новый"},
        {"order_id": 4, "customer_name": "Иванов Пётр", "product": "Канцелярия", "quantity": 1, "price": 999.99, "status": "отменён"},
        {"order_id": 5, "customer_name": "Козлов Кирилл", "product": "Электроника", "quantity": 1, "price": 5000.0, "status": "в обработке"},
    ]


def run_tests():
    """Автоматические проверки основных функций, включая граничные случаи."""
    raw = make_raw_orders()
    orders = order_cost(raw)

    # стоимость, границы категорий (999.99, 1000, 5000) и неизменность исходного списка
    assert "cost" not in raw[0]
    assert [o["cost"] for o in orders] == [1501.0, 5000.0, 1000.0, 999.99, 5000.0]
    assert [o["cost_category"] for o in orders] == ["Средний", "Крупный", "Средний", "Малый", "Крупный"]

    # фильтрация
    assert [o["order_id"] for o in filter_by_status(orders, "  ВЫПОЛНЕН ")] == [1, 2]
    assert filter_by_status(orders, "несуществующий") == []
    assert [o["order_id"] for o in filtered_by_category(orders, "кНиГи")] == [1, 3]
    assert [o["order_id"] for o in filtered_by_name(orders, "иван")] == [1, 4]
    assert [o["order_id"] for o in filter_large_orders(orders)] == [2, 5]

    # сортировка: при равной стоимости по номеру, исходный список не меняется
    assert [o["order_id"] for o in sort_orders_by_cost(orders)] == [2, 5, 1, 3, 4]
    assert [o["order_id"] for o in orders] == [1, 2, 3, 4, 5]

    # выручка, лучший покупатель, категории, пустой список
    assert income_calculation(orders) == 6501.0
    assert find_best_customer(orders) == (["Петрова Анна"], 5000.0)
    assert find_best_customer([]) == ([], 0)
    assert get_unique_products(orders) == ["Канцелярия", "Книги", "Электроника"]
    assert general_statistics([])["most_expensive_order"] is None


if __name__ == "__main__":
    main()