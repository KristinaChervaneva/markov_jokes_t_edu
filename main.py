# -*- coding: utf-8 -*-

import random
import re
import collections
import argparse
import pandas as pd

# Функция для чтения корпуса данных из CSV файла
def read_corpus(file_path):
    df = pd.read_csv(file_path)
    # Извлекаем только столбец с текстами анекдотов
    return df['text'].dropna().tolist()

# Функция для построения модели Марковских цепей (n-граммы)
def build_markov_model(corpus, n=5):  # Увеличили размер n-грамм
    model = collections.defaultdict(list)
    
    # Разбиваем каждое предложение на слова
    for line in corpus:
        words = re.findall(r'\b\w+\b', line.lower())  # Очищаем текст от пунктуации и приводим к нижнему регистру
        for i in range(len(words) - n + 1):
            key = tuple(words[i:i+n-1])  # Ключ (n-1) слова
            value = words[i+n-1]  # Следующее слово
            model[key].append(value)
    
    return model

# Функция для генерации нового анекдота с использованием n-грамм
def generate_joke(model, n=7, max_length=100, min_length=30):
    # Выбираем случайное начальное состояние
    start_key = random.choice(list(model.keys()))
    current_key = start_key
    joke = list(current_key)
    
    # Генерация анекдота, но с динамической длиной
    while len(joke) < max_length:
        if current_key in model:
            next_word = random.choice(model[current_key])
            joke.append(next_word)
            # Обновляем ключ (сдвигаем окно)
            current_key = tuple(joke[-(n-1):])
        else:
            break
    
    # Преобразуем в читаемую строку
    joke_text = ' '.join(joke).capitalize() + '.'
    
    # Если текст слишком короткий, генерируем заново
    if len(joke) < min_length:
        return generate_joke(model, n=n, max_length=max_length, min_length=min_length)
    
    return joke_text

# Функция для фильтрации и улучшения текста
def filter_and_improve_joke(joke):
    # Убираем повторяющиеся слова, чтобы избежать бессмысленных фрагментов
    joke = remove_repeated_words(joke)
    
    # Убираем ненормативную лексику
    joke = remove_profanity(joke)
    
    # Улучшаем завершение предложения, если оно незавершенное
    joke = complete_incomplete_sentences(joke)
    
    return joke

# Функция для удаления повторяющихся слов
def remove_repeated_words(text):
    words = text.split()
    result = []
    for i in range(len(words)):
        if i == 0 or words[i] != words[i - 1]:  # Убираем повторения подряд
            result.append(words[i])
    return ' '.join(result)

# Функция для удаления ненормативной лексики
def remove_profanity(text):
    profanities = ['сука', 'ебаная', 'пизда', 'мудила']  # Добавьте сюда любые слова, которые хотите исключить
    for word in profanities:
        text = text.replace(word, '[мат]')
    return text

# Функция для завершения незавершенных предложений
def complete_incomplete_sentences(text):
    if text.endswith(('и', 'но', 'так', 'что')):
        text = text.rstrip(',') + ' и так далее.'
    return text

# Основная функция для работы с аргументами командной строки
def main():
    parser = argparse.ArgumentParser(description="Генератор анекдотов с использованием марковских цепей.")
    parser.add_argument('input_file', help="Файл с анекдотами (csv, каждый анекдот в отдельной строке в столбце 'text').")
    parser.add_argument('--max_length', type=int, default=100, help="Максимальная длина генерируемого анекдота (по умолчанию 100 слов).")
    parser.add_argument('--min_length', type=int, default=30, help="Минимальная длина генерируемого анекдота (по умолчанию 30 слов).")
    parser.add_argument('--n', type=int, default=7, help="Размер n-граммы (по умолчанию 7-граммы).")
    
    args = parser.parse_args()
    
    # Чтение и обработка корпуса
    corpus = read_corpus(args.input_file)
    
    # Построение модели марковской цепи
    model = build_markov_model(corpus, n=args.n)
    
    # Генерация нового анекдота
    joke = generate_joke(model, n=args.n, max_length=args.max_length, min_length=args.min_length)
    
    # Фильтрация и улучшение текста
    joke = filter_and_improve_joke(joke)
    
    # Вывод результата
    print("Сгенерированный анекдот: \n{}".format(joke))

if __name__ == "__main__":
    main()
