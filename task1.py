# импорт необходимых библиотек
import functools
import random


# собственная функция генерации случайных чисел
def my_prng(seed=67):
    # задаём текущее состояние
    state = seed & 0xFFFF
    # чтобы генерация не сломалась, избавляемся от состояния 0
    if state == 0:
        state = 1

    # генерация очередного числа
    def next_num():
        # изменяем внешнее состояние
        nonlocal state
        # сдвигаем биты
        state ^= (state << 7) & 0xFFFF
        state ^= state >> 9
        state ^= (state << 8) & 0xFFFF
        # возвращаем последнюю цифру состояния
        return state % 10

    # возвращаем состояние
    def get_state():
        return state

    # возвращаем функции генерации и состояния
    return next_num, get_state


# питоновская функция генерации случайных чисел
def python_prng(seed=67):
    # задаём сид для генерации
    rnd = random.Random(seed)

    # генерация очередного числа
    def next_num():
        return rnd.randint(0, 9)

    # возвращаем состояние
    def get_state():
        return rnd.getstate()[1]

    # возвращаем функции генерации и состояния
    return next_num, get_state


# функция обновления словаря для reduce
def count_digit(acc, cur):
    acc[cur] += 1
    return acc


# функция анализа функции генерации случайных чисел
def evaluate(prng_func, count=10_000, seed=67):
    # задаём "генератор" чисел
    gen, _ = prng_func(seed)
    # список всех сгенерированных чисел
    nums_list = list(map(lambda _: gen(), range(count)))
    # словарь частот каждого числа
    total = functools.reduce(
        count_digit,
        nums_list,
        {num: 0 for num in range(10)}
    )
    # словарь частот каждого числа в процентах
    total_percents = {num: total[num] / count * 100 for num in range(10)}
    # идеал для расчёта отклонения
    ideal = count / 10
    # среднеквадратическое отклонение
    deviation = (functools.reduce(
        lambda acc, cur: acc + (cur - ideal) ** 2,
        total.values(),
        0.0
    ) / 10) ** 0.5
    print("-Частота цифр-")
    for num in range(10):
        print(f"{num}: {total_percents[num]:.2f}%")
    print(f"Отклонение: {deviation:.5f}")


# функция нахождения периода состояния
def period_detect(prng_func, seed=67, max_count=100_000):
    # задаём "генераторы" чисел и состояний
    gen, get_state = prng_func(seed)
    # словарь "увиденных" состояний: ключ - состояние, значение - шаг
    states = {get_state(): 0}
    # выполняем max_count раз
    for step in range(1, max_count + 1):
        # получаем очередное число
        gen()
        # получаем очередное состояние
        current_state = get_state()
        # если состояние есть в словаре, возвращаем разницу 1-й и текущей "встреч"
        if current_state in states:
            return step - states[current_state]
        # иначе добавляем его в словарь
        states[current_state] = step
    # если период не найден, то он больше max_count
    return f"Период больше {max_count}"


# сид для генерации
SEED = 2027
print("===Анализ my_prng===")
evaluate(my_prng, 10_000, SEED)
print(f"Период: {period_detect(my_prng, SEED)}")
print("===Анализ python_prng===")
evaluate(python_prng, 10_000, SEED)
