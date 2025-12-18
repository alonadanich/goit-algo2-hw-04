from trie import Trie


class Homework(Trie):
    """
    Розширення базового Trie двома методами:
    - count_words_with_suffix(pattern): рахує, скільки слів закінчується на pattern
    - has_prefix(prefix): перевіряє, чи є хоч одне слово з таким префіксом
    """

    def _validate_string(self, value, name: str) -> None:
        """
        Перевіряє, що аргумент є рядком.
        Якщо ні — піднімає TypeError (обробка некоректних даних).
        """
        if not isinstance(value, str):
            raise TypeError(f"{name} must be a string")

    def count_words_with_suffix(self, pattern) -> int:
        """
        Повертає кількість слів у Trie, які закінчуються на заданий суфікс pattern.
        Враховує регістр. За відсутності слів повертає 0.
        """
        self._validate_string(pattern, "pattern")

        count = 0
        # Проходимо всі слова, які зберігає базовий Trie
        for word in self.keys():
            # Перестраховка: переконуємося, що це рядок
            if isinstance(word, str) and word.endswith(pattern):
                count += 1

        return count  # завжди int

    def has_prefix(self, prefix) -> bool:
        """
        Повертає True, якщо існує хоча б одне слово з префіксом prefix.
        Інакше повертає False.
        """
        self._validate_string(prefix, "prefix")

        # Прагнемо використати ефективний метод базового Trie – keys_with_prefix
        try:
            for _ in self.keys_with_prefix(prefix):
                # знайшли хоч одне слово з таким префіксом
                return True
            return False
        except AttributeError:
            # Якщо в базовому Trie немає keys_with_prefix,
            # робимо запасний варіант – повний перебір
            for word in self.keys():
                if isinstance(word, str) and word.startswith(prefix):
                    return True
            return False


if __name__ == "__main__":
    # БАЗОВІ ДАНІ ДЛЯ ТЕСТІВ 
    trie = Homework()
    words = ["apple", "application", "banana", "cat"]
    for i, word in enumerate(words):
        trie.put(word, i)

    # 1. БАЗОВІ ПЕРЕВІРКИ ІЗ ЗАВДАННЯ (КРИТЕРІЇ 1–2)
    # count_words_with_suffix
    assert trie.count_words_with_suffix("e") == 1  # apple
    assert trie.count_words_with_suffix("ion") == 1  # application
    assert trie.count_words_with_suffix("a") == 1  # banana
    assert trie.count_words_with_suffix("at") == 1  # cat

    # has_prefix
    assert trie.has_prefix("app") is True  # apple, application
    assert trie.has_prefix("bat") is False
    assert trie.has_prefix("ban") is True  # banana
    assert trie.has_prefix("ca") is True  # cat

    # 2. ПЕРЕВІРКА: "за відсутності слів повертає 0" (КРИТЕРІЙ 1)
    assert trie.count_words_with_suffix("zzz") == 0  # такого суфікса немає
    assert trie.count_words_with_suffix("pp") == 0  # жодне слово так не закінчується

    # 3. ПЕРЕВІРКА РЕГІСТРУ (КРИТЕРІЇ 1–2)
    trie2 = Homework()
    trie2.put("apple", 1)
    trie2.put("Apple", 2)  # інше слово через велику літеру

    # суфікс "e" — обидва закінчуються на 'e'
    assert trie2.count_words_with_suffix("e") == 2
    # суфікс "ple" — теж 2
    assert trie2.count_words_with_suffix("ple") == 2
    # суфікс "Ple" — тільки "Apple"
    assert trie2.count_words_with_suffix("Ple") == 0

    # префікс з урахуванням регістру
    assert trie2.has_prefix("app") is True  # apple
    assert trie2.has_prefix("App") is True  # Apple
    assert trie2.has_prefix("APP") is False  # нікого немає з таким префіксом

    # 4. ПЕРЕВІРКА ОБРОБКИ НЕКОРЕКТНИХ ДАНИХ (КРИТЕРІЙ 4)
    wrong_inputs = [123, None, 3.14, ["a"], {"x": 1}]
    for bad in wrong_inputs:
        try:
            trie.count_words_with_suffix(bad)
            raise AssertionError(
                "count_words_with_suffix не підняв TypeError для некоректних даних"
            )
        except TypeError:
            pass  # очікувана поведінка

        try:
            trie.has_prefix(bad)
            raise AssertionError("has_prefix не підняв TypeError для некоректних даних")
        except TypeError:
            pass  # очікувана поведінка

    # 5. ПРОСТА ПЕРЕВІРКА ЕФЕКТИВНОСТІ НА ВЕЛИКОМУ НАБОРІ (КРИТЕРІЙ 5)
    big_trie = Homework()
    base_word = "word"
    for i in range(10000):  # 10 тисяч слів
        big_trie.put(f"{base_word}{i}", i)

    # маємо знайти купу слів із суфіксом "0"
    cnt = big_trie.count_words_with_suffix("0")
    assert isinstance(cnt, int)

    # і перевірка has_prefix на великому наборі
    assert big_trie.has_prefix("word1") is True
    assert big_trie.has_prefix("zzz") is False

    print("✅ Усі ручні тести для Homework пройдено успішно.")
