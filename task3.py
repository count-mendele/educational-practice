# импорт необходимых библиотек
import functools
try:
    import hashlib
except ImportError:
    hashlib = None

# маска 32 бит
MASK32 = 0xFFFFFFFF


# функция циклического сдвига 32-битного числа влево на shift бит
def rotl32(value, shift):
    return ((value << shift) | (value >> (32 - shift))) & MASK32


# функция дополнения сообщения
def padding(msg):
    # задаём начальное дополнение
    data = 0
    # приписываем Unicode-код на 8 бит каждого символа
    for char in msg:
        data = (data << 8) | ord(char)
    # приписываем бит 1 - конец сообщения
    data = (data << 1) | 1
    # кол-во бит в сообщении
    msg_bits = 8 * len(msg)
    # кол-во бит в сообщении с единицей
    total_bits = msg_bits + 1
    # кол-во нулевых бит в конце
    zero_bits = (448 - total_bits) % 512
    # приписываем нули
    data = data << zero_bits
    # приписываем 64-битную исходную длину сообщения
    data = (data << 64) | msg_bits
    # кол-во блоков по 512 бит
    blocks_num = (total_bits + zero_bits + 64) // 512
    # маска 512 бит
    mask512 = (1 << 512) - 1
    # нарезаем дополнение на 512-битные блоки
    for block_ind in range(blocks_num - 1, -1, -1):
        yield (data >> (block_ind * 512)) & mask512


# функция генерации раундовых слов для 512-битного блока
def gen_word(block):
    # список слов
    words = [0] * 80
    # 80 раундов
    for ind in range(80):
        # первые 16 слов - части блока
        if ind < 16:
            words[ind] = (block >> (32 * (15 - ind))) & MASK32
        # оставшиеся слова - результат XOR четырёх прошлых слов, циклически сдвинутый на 1 бит
        else:
            words[ind] = rotl32(words[ind - 3] ^ words[ind - 8] ^ words[ind - 14] ^ words[ind - 16], 1)

    # замыкание возвращает очередное слово
    def make_generator(num):
        return words[num]

    # возвращаем замыкание, "помнящее" список слов
    return make_generator


# функция алгоритма SHA-1
def sha1(msg):
    # стандартные стартовые 32-битные числа
    H = [0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476, 0xC3D2E1F0]
    # перебираем по одному 512-битному блоку из генератора дополнений
    for block in padding(msg):
        # задаём генератор раундовых слов
        W = gen_word(block)
        # копируем текущее состояние H в 5 рабочих регистров перед раундами
        A, B, C, D, E = H
        # проходим раунды
        for round_ind in range(80):
            # раунды 0, 1, ..., 19
            if round_ind < 20:
                f = (B & C) | ((~B & MASK32) & D)
                K = 0x5A827999
            # раунды 20, 21, ..., 39
            elif round_ind < 40:
                f = B ^ C ^ D
                K = 0x6ED9EBA1
            # раунды 40, 41, ..., 59
            elif round_ind < 60:
                f = (B & C) | (B & D) | (C & D)
                K = 0x8F1BBCDC
            # раунды 60, 61, ..., 79
            else:
                f = B ^ C ^ D
                K = 0xCA62C1D6
            # все числа "двигаются по кругу"
            temp = (rotl32(A, 5) + f + E + K + W(round_ind)) & MASK32
            E = D
            D = C
            C = rotl32(B, 30)
            B = A
            A = temp
        # прибавляем числа к текущему состоянию
        H[0] = (H[0] + A) & MASK32
        H[1] = (H[1] + B) & MASK32
        H[2] = (H[2] + C) & MASK32
        H[3] = (H[3] + D) & MASK32
        H[4] = (H[4] + E) & MASK32
    # склеиваем 5 чисел в 40-символьную hex-строку
    return make_hash_str(H)


# функция перевода хеша в hex-строку
def make_hash_str(hash_):
    # переводим результат sha-1 в hex-строку
    res = hex(functools.reduce(lambda a, b: (a << 32) | b, hash_, 0))[2:]
    # длина строки
    res_len = len(res)
    # если строка полная, возвращаем её
    if res_len == 40:
        return res
    # иначе добиваем её ведущими нулями
    return "0" * (40 - res_len) + res


# 8 тестов
tests = [
    ("", "da39a3ee5e6b4b0d3255bfef95601890afd80709"),
    ("abc", "a9993e364706816aba3e25717850c26c9cd0d89d"),
    ("a" * 55, "c1c8bbdc22796e28c0e15163d20899b65621d65a"),
    ("a" * 56, "c2db330f6083854c99d4b5bfb6e8f29f201be699"),
    ("a" * 64, "0098ba824b5c16427bd7a1122a5a442a25ec644d"),
    (
        "abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq",
        "84983e441c3bd26ebaae4aa1f95129e5e54670f1",
    ),
    (
        "The quick brown fox jumps over the lazy dog",
        "2fd4e1c67a2d28fced849ee1bb76e7391b93eb12",
    ),
    (
        "The quick brown fox jumps over the lazy cog",
        "de9f2c7fd25e1b3afad3e85a0bd17d9b100db4b3",
    ),
]
# перебираем тестовые сообщения и получаемые хеши
for msg, ref_hex in tests:
    # если импортирована hashlib, то считаем через встроенную функцию
    if hashlib is not None:
        expected_hash = hashlib.sha1(msg.encode("ascii")).hexdigest()
    # иначе используем заданный хеш
    else:
        expected_hash = ref_hex
    # хеш, полученный через собственную функцию
    my_hash = sha1(msg)
    # статус совпадения хешей
    status = "OK" if my_hash == expected_hash else "ERR"
    # сообщение в выводе
    label = msg if len(msg) <= 10 else f"{msg[:10]}... (len = {len(msg)})"
    # вывод получившихся хешей
    print(f"[{status}] {label:20} -> {my_hash}")
    # проверка на совпадение хешей
    assert my_hash == expected_hash, f"Не совпало для {msg}: {my_hash} != {expected_hash}"
print("--Все тесты пройдены--")

# пример лавинного эффекта (изменение 1 символа)
hash_dog = sha1("The quick brown fox jumps over the lazy dog")
hash_dot = sha1("The quick brown fox jumps over the lazy dot")
# кол-во изменений бит
diff_bits = bin(int(hash_dog, 16) ^ int(hash_dot, 16)).count("1")
print("Пример лавинного эффекта:")
print(f"dog -> {hash_dog}\ndot -> {hash_dot}")
print(f"Изменилось {diff_bits} из 160 бит ({diff_bits / 160 * 100:.2f}%)")
