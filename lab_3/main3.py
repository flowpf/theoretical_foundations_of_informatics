from pathlib import Path
from data_structures_3 import Node, linked_list, stack, queue

valid_priorities = ['обычная', 'срочная']
valid_types = ['ремонт', 'консультация', 'установка']

class ServiceCenter:
    '''Класс для управления заявками сервисного центра'''
    def __init__(self):
        self.requests_history = linked_list()
        self.request_stack = stack()
        self.hash_table = {}
        self.norm_queue = queue()
        self.urg_queue = queue()
        self.errors = []
        self.req_count = 0
        self.unique_categories = set()
        self.unique_requests = set()

    def load_requests(self, path):
        "Загрузка заявок из файла, отсмотр ошибок и распределение их по очередям"
        try:
            with open(path, encoding="utf-8") as file:
                for l_num, line in enumerate(file, 1):
                    line = line.strip()
                    if not line:
                        continue
                    
                    parts = line.split(';')
                    if len(parts) != 5:
                        self.errors.append(f'Line {l_num}: неверное кол-во полей')
                        continue
                    num, client, r_type, category, priority = [p.strip() for p in parts]
                
                    try:
                        num = int(num)
                        if num<0:
                            raise ValueError
                    except ValueError:
                        self.errors.append(f'line {l_num}: недопустимый номер обращения')
                        continue

                    if num in self.unique_requests:
                        self.errors.append(f'line {l_num}: дублируется номер обращения') 
                        continue
                    

                    if not client:
                        self.errors.append(f'line {l_num}: клиент -- пустая строка')
                        continue

                    if r_type not in valid_types:
                        self.errors.append(f'line {l_num}: недопустимый тип обращения')
                        continue

                    if not category:
                        self.errors.append(f'line {l_num}: категория -- пустая строка')
                        continue

                    if priority not in valid_priorities:
                        self.errors.append(f'line {l_num}: приоритет не входит в перечень допустимых')
                        continue
                    self.unique_categories.add(category)
                    self.unique_requests.add(num)
                    self.req_count += 1
                    req = {
                        'number': num,
                        'arrival_order': self.req_count,
                        'client': client,
                        'type': r_type,
                        'category': category,
                        'priority': priority
                    }
                    self.hash_table[num] = req
                    self.request_stack.push(num)
                    
                    if req['priority'] == 'срочная':
                        self.urg_queue.enqueue(Node(req))
                    else:
                        self.norm_queue.enqueue(Node(req))
        
        except FileNotFoundError:
            self.errors.append(f'File {path} не найден')
            print(f'Файл {path} не найден. Проверьте, что requests.txt находится рядом с main3.py.')


    def show_queue(self, queue_obj):
        '''Показывает заявки в очереди'''
        if queue_obj.head is None:
            print('  (пусто)')
            return
        current = queue_obj.head
        while current is not None:
            req = current.value
            print(f"  №{req['number']} | {req['client']} | {req['type']} | {req['priority']}")
            current = current.next
            

    def implement_req(self):
        """Обслуживание заявок по приоритету: сначала срочные, потом обычные"""
        
        if self.urg_queue.head is not None:
            req = self.urg_queue.dequeue()
            
            print(f'Обслужена срочная заявка №{req["number"]} от клиента {req["client"]}')
        
        elif self.norm_queue.head is not None:
            req = self.norm_queue.dequeue()
            
            print(f'Обслужена обычная заявка №{req["number"]} от клиента {req["client"]}')
        else: 
            print('Нет заявок, очереди пусты')
            return None

        req['wait_steps'] = len(self.requests_history)
        self.requests_history.add_to_tail(Node(req))
        return req['number']


    def cancel_request(self):
        '''Удаляем заявку по номеру из очередей срочных и обычных заявок'''
        try:
            n = int(input('Введите номер заявки, которую хотите удалить: ').strip())
        except ValueError:
            print('Неверный формат номера.')
            return False
        
        try:
            if self.urg_queue.delete_by_number(n):
                self.hash_table.pop(n, None)  # Удаляем из хэш-таблицы
                print(f'Заявка номер {n} была удалена из срочной очереди')
                return True
            
            elif self.norm_queue.delete_by_number(n):
                self.hash_table.pop(n, None)  # Удаляем из хэш-таблицы
                print(f'Заявка номер {n} была удалена из обычной очереди')
                return True
            
            else:
                print('Заявки нет в очередях')            
                return False
        except IndexError:
            print('Заявки нет в очередях (очередь пуста)')
            return False


    def cancel_last_request(self):
        """Отменяем последнюю принятую заявку из стека"""
        try:
            num = self.request_stack.pop()

            if self.urg_queue.delete_by_number(num):
                self.hash_table.pop(num, None)
                print(f'Отменена последняя срочная заявка №{num}')

            elif self.norm_queue.delete_by_number(num):
                self.hash_table.pop(num, None)
                print(f'Отменена последняя обычная заявка №{num}')

            else:
                print(f'Заявка №{num} уже отсутствует в очередях')

        except IndexError:
            print('Стек пуст, отменять нечего')


    def show_history(self):
        """Показать историю обслуживания."""
        served = self.requests_history.values_recursive(self.requests_history.head)
        if not served:
            print('(пусто)')
            return
        for r in served:
            print(f"  №{r['number']} | {r['client']} | {r['type']} | {r['priority']}")


    def reverse_history(self):
        """Развернуть историю обслуживания."""
        self.requests_history.reverse()
        print('История развёрнута. Текущий порядок:')
        self.show_history()

    
    def make_statistics(self, print_results=True):
        """Статистика по типам заявок: количество, число срочных,
        среднее и максимальное время ожидания"""
        served = self.requests_history.values_recursive(self.requests_history.head)

        stats = {
            r_type: {'count': 0, 'urgent': 0, 'avg_wait': None, 'max_wait': None}
            for r_type in valid_types
        }

        if not served:
            if print_results:
                print('Статистика по типам заказов:')
                print('  (нет данных)')
            return stats

        wait_sum = {r_type: 0 for r_type in valid_types}

        for req in served:
            r_type = req['type']
            wait = req['wait_steps']
            s = stats[r_type]

            s['count'] += 1
            if req['priority'] == 'срочная':
                s['urgent'] += 1
            wait_sum[r_type] += wait
            s['max_wait'] = wait if s['max_wait'] is None else max(s['max_wait'], wait)

        for r_type in valid_types:
            if stats[r_type]['count'] > 0:
                stats[r_type]['avg_wait'] = wait_sum[r_type] / stats[r_type]['count']

        if print_results:
            print('Статистика по типам заказов:')
            for r_type in valid_types:
                s = stats[r_type]
                print(f'  {r_type}:')
                print(f'    всего заявок: {s["count"]}')
                print(f'    из них срочных: {s["urgent"]}')
                if s['count'] > 0:
                    print(f'    среднее ожидание: {s["avg_wait"]:.2f}')
                    print(f'    максимальное ожидание: {s["max_wait"]}')
                else:
                    print('    среднее ожидание: —')
                    print('    максимальное ожидание: —')

        return stats



    def find_request_by_number(self, num):
        """Найти заявку по номеру."""
        try:
            num = int(num)
        except ValueError:
            print('Неверный формат номера.')
            return None
            
        req = self.hash_table.get(num)
        if req is None:
            print(f'Заявка с номером {num} не найдена.')
        else:
            print(f"  №{req['number']} | {req['client']} | {req['type']} | {req['priority']}")
        return req


    def build_report(self):
        """Формирует отчет и возвращает его в виде списка строк"""
        lines = []
        lines.append(f'1. Количество корректных записей: {self.req_count}')
        lines.append("")
        lines.append(f"2. Количество некорректных записей: {len(self.errors)}")
        lines.append("")
        lines.append(f"3. Перечень уникальных категорий: {sorted(self.unique_categories)}")
        lines.append("")
        
        stats = self.make_statistics(print_results=False)
        
        lines.append('4. Статистика по типам заказов в обслуженных заявках:')
        for r_type in valid_types:
            s = stats[r_type]
            if s['count'] > 0:
                lines.append(
                    f'   {r_type}: всего={s["count"]}, срочных={s["urgent"]}, '
                    f'среднее ожидание={s["avg_wait"]:.2f}, '
                    f'максимальное ожидание={s["max_wait"]}'
                    )
            else:
                lines.append(f'   {r_type}: нет обслуженных заявок')
        lines.append("")
        served_list = self.requests_history.values_recursive(self.requests_history.head)
        lines.append('5. Список обслуженных заявок:')
        if not served_list:
            lines.append('   (пусто)')
        else:
            for r in served_list:
                lines.append(
                    f'   №{r["number"]} | {r["client"]} | {r["type"]} | '
                    f'{r["priority"]} | ожидание={r["wait_steps"]}'
                )
        lines.append("")
        lines.append('6. Список ошибок входных данных:')
        if not self.errors:
            lines.append('   (ошибок нет)')
        else:
            for x in self.errors:
                lines.append(f'   {x}')
        return lines


    menu_text = """
    === Заявки от клиентов сервисного центра ===
    1. Показать заявки в очередях
    2. Обслужить заявку
    3. Отменить заявку по номеру
    4. Отменить последнюю принятую заявку
    5. Показать историю обслуживания
    6. Развернуть историю
    7. Показать статистику
    8. Найти заявку по номеру
    9. Сохранить отчёт
    0. Завершить программу 
    """


    def main_menu(self):
        while True:
            print(self.menu_text)
            choice = input('Выберите пункт меню: ').strip()
            
            if choice == '0': 
                print('Выход из меню')
                break

            elif choice == '1': 
                print('\n--- Срочные заявки ---')
                self.show_queue(self.urg_queue)
                print("\n--- Обычные заявки ---")
                self.show_queue(self.norm_queue)
            
            elif choice == '2':
                self.implement_req()

            elif choice == '3':
                self.cancel_request()

            elif choice == '4':
                self.cancel_last_request()

            elif choice == '5':
                print('\n--- История обслуживания ---')
                self.show_history()
            elif choice == '6':
                self.reverse_history()
            
            elif choice == '7':
                self.make_statistics(print_results=True)

            elif choice == '8':
                num = input('Введите номер заявки: ')
                self.find_request_by_number(num)

            elif choice == '9':
                report_lines = self.build_report()
                # Формируем путь: папка, где лежит main3.py + report.txt
                report_path = Path(__file__).resolve().with_name('report.txt')
                with open(report_path, 'w', encoding='utf-8') as f:
                    for line in report_lines:
                        f.write(line + '\n')
                print(f"Отчет был успешно сохранен в файле: {report_path}")
            else:
                print('Неверный пункт меню. Попробуйте снова.')


def main():
    """Главная функция для запуска программы"""
    service_center = ServiceCenter()
    service_center.load_requests(Path(__file__).resolve().with_name('requests.txt'))
    service_center.main_menu()


##### Assertions for ServiceCenter functionality #####
# вспомогательная функция, чтобы не писать словарь каждый раз
def make_req(num, priority='обычная'):
    return {
        'number': num,
        'arrival_order': num,
        'client': f'Клиент{num}',
        'type': 'ремонт',
        'category': 'общая',
        'priority': priority,
    }

# 1. очередь: добавили и достали (должно быть FIFO)
q = queue()
q.enqueue(Node(make_req(1)))
q.enqueue(Node(make_req(2)))
assert q.dequeue()['number'] == 1
assert q.dequeue()['number'] == 2


# 2. срочная должна обслуживаться раньше обычной
sc = ServiceCenter()
sc.urg_queue.enqueue(Node(make_req(10, 'срочная')))
sc.norm_queue.enqueue(Node(make_req(20)))
assert sc.implement_req() == 10
assert sc.implement_req() == 20


# 3. из пустой очереди нельзя достать -> IndexError
try:
    queue().dequeue()
    assert False, 'должен был быть IndexError'
except IndexError:
    pass

# 4. удаляем заявку из середины очереди
q = queue()
for n in (1, 2, 3, 4):
    q.enqueue(Node(make_req(n)))
assert q.delete_by_number(3) is True
assert q.size == 3
# проверяем, что порядок оставшихся не сломался
left = []
while q.size > 0:
    left.append(q.dequeue()['number'])
assert left == [1, 2, 4]


# 5. удаляем заявку которой -> False
q = queue()
q.enqueue(Node(make_req(1)))
assert q.delete_by_number(999) is False


# 6. с пустого стека снять нельзя -> IndexError
try:
    stack().pop()
    assert False, 'должен был быть IndexError'
except IndexError:
    pass

# 7. корректность разворота связного списка
ll = linked_list()
for n in (1, 2, 3):
    ll.add_to_tail(Node(n))

ll.reverse()

assert ll.values_recursive(ll.head) == [3, 2, 1]
assert ll.head.value == 3
assert ll.tail.value == 1


# 8. рекурсивный обход списка (и базовый случай)
ll = linked_list()
for n in (10, 20, 30):
    ll.add_to_tail(Node(n))
assert ll.values_recursive(ll.head) == [10, 20, 30]
assert ll.values_recursive(None) == []


# 9.отсутствие накопления состояния между вызовами функции
ll1 = linked_list()
ll1.add_to_tail(Node(1))
ll2 = linked_list()
assert len(ll1) == 1
assert len(ll2) == 0


# 10.неизменяемость переданной коллекции после вызова функции
q = queue()
q.enqueue(Node(make_req(1)))
q.enqueue(Node(make_req(2)))
size_before = q.size
head_before = q.head.value['number']
# «читаем» очередь, не удаляя
cur = q.head
nums = []
while cur is not None:
    nums.append(cur.value['number'])
    cur = cur.next
assert nums == [1, 2]
assert q.size == size_before
assert q.head.value['number'] == head_before

print('\nВсе проверки пройдены.')


if __name__ == '__main__':
    main()