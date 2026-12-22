# импорт необходимых библиотек
import functools
import random
import string


# собственная хеш-функция
def my_hash(text, num):
    # стандартная начальная константа
    hash_ = 2166136261
    # выполняем для всех символов в тексте
    for char in text:
        # превращение в хеш
        hash_ ^= ord(char)
        hash_ = (hash_ * 16777619) & 0xFFFFFFFF
    # обрезаем хеш до значения 0, 1, ..., num - 1
    return hash_ % num


# класс хеш-таблицы
class HashTable:
    # поля класса
    def __init__(self, size):
        # размер таблицы
        self.size = size
        # бакеты
        self.buckets = [[] for _ in range(size)]
        # индекс бакета
        self._ind = 0

    # метод вставки
    def insert(self, key):
        # индекс бакета
        ind = my_hash(key, self.size)
        # если ключ не в бакете, добавляем его
        if key not in self.buckets[ind]:
            self.buckets[ind].append(key)

    # метод проверки на содержание
    def __contains__(self, key):
        # индекс бакета
        ind = my_hash(key, self.size)
        # возвращаем булево значение наличия ключа в нужном бакете
        return key in self.buckets[ind]

    # метод итерации
    def __iter__(self):
        # сброс индексов
        self._ind = 0
        # возвращаем саму таблицу
        return self

    # метод вызова очередного бакета
    def __next__(self):
        # если размер не превосходит индекс, вызываем исключение остановки итерации
        if self._ind >= self.size:
            raise StopIteration
        # длина очередного бакета
        length = len(self.buckets[self._ind])
        # обновляем индекс
        self._ind += 1
        # возвращаем длину бакета
        return length


# функция генерации строки из случайных символов (цифр и строчной латиницы)
def random_str(num):
    alphabet = string.ascii_lowercase + string.digits
    return "".join(random.choice(alphabet) for _ in range(num))


# задаём сид для проверки
random.seed(2026)
# размер таблицы
TABLE_SIZE = 31
# размер строк
STR_SIZE = 8
# хеш-таблица
my_table = HashTable(TABLE_SIZE)
# множество строк
str_set = set()
# пока множество не заполним квадратом размера строк, добавляем очередное слово
while len(str_set) < TABLE_SIZE ** 2:
    str_set.add(random_str(STR_SIZE))
# добавляем строки в таблицу
for elem in str_set:
    my_table.insert(elem)
# создаём список из длин бакетов
lengths = list(my_table)
# проверка на вставку всех строк
assert sum(lengths) == TABLE_SIZE ** 2, "Not all strings inserted"
# проверка на размер таблицы
assert len(lengths) == TABLE_SIZE, "The table size is invalid"
# кол-во всех строк
total = sum(lengths)
# "идеальное" кол-во строк в каждом бакете
ideal = total / TABLE_SIZE
# кол-во пустых бакетов
empty_buckets = lengths.count(0)
# ско от средней длины бакета
deviation = (functools.reduce(
    lambda acc, cur: acc + (cur - ideal) ** 2,
    lengths,
    0.0
) / TABLE_SIZE) ** 0.5
print(f"Размер таблицы: {TABLE_SIZE}")
print(f"Кол-во строк в таблице: {total}")
print(f"Длины бакетов:\n{lengths}")
print(f"Идеальная средняя длина бакета: {ideal:.1f}")
print(f"Минимальная длина бакета: {min(lengths)}")
print(f"Максимальная длина бакета: {max(lengths)}")
print(f"Кол-во пустых бакетов: {empty_buckets}")
print(f"СКО: {deviation:.5f}")
