class Node():
    def __init__(self, value, next = None):
            self.value = value
            self.next = next
    
    def __repr__(self):
            return f'Node({self.value!r})'

class linked_list():
    def __init__(self):
        self.head = None
        self.tail = None
    
    def add_to_tail(self,item):
        if self.head == None:
            self.head = item
            self.tail = item
        else:
            self.tail.next = item
            self.tail = item

    def find(self,value):
        node = self.head
        while node is not None:
            if node.value == value:
                return value
            node = node.next
        return None


    def __len__(self):
        c = 0
        node = self.head
        while node is not None:
            c+=1
            node = node.next
        return c
    
    def reverse(self):
         prev = None
         current = self.head
         old_head = self.head
         while current is not None:
              nxt = current.next
              current.next = prev
              prev = current
              current = nxt
         self.head = prev
         self.tail= old_head

    def values_recursive(self, node):
        """Возвращает список значений, начиная с node, рекурсивным обходом."""
        if node is None:
                return []
        return [node.value] + self.values_recursive(node.next)
    
    def __repr__(self):
        values = []
        node = self.head
        while node is not None:
            values.append(repr(node.value))
            node = node.next
        return '->'.join(values)

class stack():
    def __init__(self):
         self.head= None
         self.size = 0
    
    def push(self,value):
         self.head = Node(value, self.head)
         self.size +=1
    
    def pop(self):
        if self.head is None:
             raise IndexError('empty stack')
        else:
             node = self.head
             self.head = node.next
             self.size -=1
             return node.value
    def peek(self):
         if self.head is None:
              raise IndexError('empty stack')
         else:
              return self.head.value
    
    def __repr__(self):
            values = []
            node = self.head
            while node is not None:
                values.append(repr(node.value))
                node = node.next
            return '-'.join(values) if values else 'пусто'

class queue():
    def __init__(self):
          self.head = None
          self.tail = None
          self.size = 0
    
    def enqueue(self, item):
        self.size +=1
        if self.head is None:
             self.head = item
             self.tail = item
        else:
             self.tail.next = item
             self.tail = item

    def dequeue(self):
        if self.head is None:
             raise IndexError("пустая очередь")
        else:
             node = self.head
             self.head = node.next
             self.size -=1
             if self.head is None:
                  self.tail= None
             return node.value

    def delete_by_number(self,num):
        current = self.head
        prev = None
        if self.head is None:
             raise IndexError('empty queue')
        else:
            while current is not None:
                if current.value['number'] ==num:
                    self.size -=1   
                    if prev is None:
                        self.head = current.next
                        if self.head is None:
                             self.tail = None
                       
                    elif current.next is None: #хвост
                        self.tail= prev
                        prev.next = None
                        
                    else:
                         prev.next=current.next
                        
                    
                    return True  
                else:
                    prev = current
                    current = current.next
            return False 
        
    def __repr__(self):
        values = []
        node = self.head
        while node is not None:
            # Берем номер и клиента из словаря
            req = node.value
            values.append(f"[{req['number']}] {req['client']}")
            node = node.next
        return " - ".join(values) if values else "(пусто)"          


