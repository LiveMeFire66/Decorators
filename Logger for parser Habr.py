import requests
from bs4 import BeautifulSoup
from datetime import datetime
import os


# Базовый декоратор logger из задания
def logger(old_function):
    def new_function(*args, **kwargs):
        # Вызываем оригинальную функцию
        result = old_function(*args, **kwargs)

        # Формируем строку для логирования
        log_entry = f"{datetime.now()} | {old_function.__name__} | args: {args} | kwargs: {kwargs} | result: {type(result).__name__}\n"

        # Записываем в файл
        with open('habr_parser.log', 'a', encoding='utf-8') as f:
            f.write(log_entry)

        return result

    return new_function


# Декорируем основные функции для логирования
@logger
def fetch_page(url):
    """Загрузка страницы"""
    print(f"Загружаем страницу: {url}")
    response = requests.get(url)
    response.raise_for_status()  # Проверяем успешность запроса
    return response


@logger
def parse_articles(html_content):
    """Парсинг статей из HTML"""
    soup = BeautifulSoup(html_content, 'html.parser')
    articles = soup.find_all('article')
    print(f"Найдено статей: {len(articles)}")
    return articles


@logger
def check_keywords_in_article(article, keywords):
    """Проверка статьи на наличие ключевых слов"""
    preview_text = article.get_text().lower()

    # Проверяем каждое ключевое слово
    found_keywords = []
    for keyword in keywords:
        if keyword.lower() in preview_text:
            found_keywords.append(keyword)

    return found_keywords


@logger
def extract_article_info(article):
    """Извлечение информации из статьи"""
    # Извлекаем заголовок
    title_element = article.find('h2')
    title = title_element.text.strip() if title_element else 'Без заголовка'

    # Извлекаем ссылку на статью
    link_element = article.find('a', class_='tm-article-snippet__title-link')
    if link_element:
        link = 'https://habr.com' + link_element.get('href')
    else:
        link = 'Ссылка не найдена'

    # Извлекаем дату публикации
    time_element = article.find('time')
    date = time_element.get('title') if time_element else 'Дата не указана'

    return {
        'title': title,
        'link': link,
        'date': date
    }


@logger
def main_parser(keywords):
    """Основная функция парсера Habr"""
    print(f"Поиск статей по ключевым словам: {keywords}")
    print("=" * 80)

    URL = 'https://habr.com/ru/all/'

    # Шаг 1: Загружаем страницу
    response = fetch_page(URL)

    # Шаг 2: Парсим статьи
    articles = parse_articles(response.text)

    found_articles_count = 0

    # Шаг 3: Проходим по каждой статье
    for idx, article in enumerate(articles, 1):
        # Проверяем ключевые слова
        found_keywords = check_keywords_in_article(article, keywords)

        # Если найдены ключевые слова
        if found_keywords:
            found_articles_count += 1

            # Извлекаем информацию о статье
            article_info = extract_article_info(article)

            # Выводим результат
            print(f"\nСтатья #{found_articles_count}")
            print(f"Найденные ключевые слова: {', '.join(found_keywords)}")
            print(f"{article_info['date']} - {article_info['title']} - {article_info['link']}")

    # Итоговая статистика
    print("\n" + "=" * 80)
    print(f"ИТОГ: Найдено {found_articles_count} статей из {len(articles)}")

    return found_articles_count


# Функция для просмотра лог-файла
@logger
def show_log():
    """Показывает содержимое лог-файла"""
    log_file = 'habr_parser.log'

    if os.path.exists(log_file):
        print("\n" + "=" * 80)
        print("СОДЕРЖИМОЕ ЛОГ-ФАЙЛА:")
        print("=" * 80)

        with open(log_file, 'r', encoding='utf-8') as f:
            log_content = f.read()
            print(log_content)

        return len(log_content.split('\n'))
    else:
        print("Лог-файл не найден!")
        return 0


# Функция для тестирования (аналогично test_1 из задания)
@logger
def test_habr_parser():
    """Тестирование парсера Habr"""
    print("ТЕСТИРОВАНИЕ ПАРСЕРА HABR")
    print("=" * 80)

    # Очищаем лог-файл перед тестированием
    log_file = 'habr_parser.log'
    if os.path.exists(log_file):
        os.remove(log_file)

    # Определяем список ключевых слов:
    KEYWORDS = ['дизайн', 'фото', 'web', 'python']

    # Запускаем парсер
    found_count = main_parser(KEYWORDS)

    # Проверяем лог-файл
    assert os.path.exists(log_file), f'файл {log_file} должен существовать'

    with open(log_file, encoding='utf-8') as log_file_content:
        log_content = log_file_content.read()

    # Проверяем, что в логе есть записи о вызовах функций
    function_names = ['fetch_page', 'parse_articles', 'check_keywords_in_article',
                      'extract_article_info', 'main_parser']

    for func_name in function_names:
        assert func_name in log_content, f'должна записаться функция {func_name}'

    print("\n" + "=" * 80)
    print(f"ТЕСТ ПРОЙДЕН УСПЕШНО!")
    print(f"Найдено статей: {found_count}")
    print(f"Лог записан в файл: {log_file}")

    return found_count


# Альтернативная версия с оригинальным кодом, обернутым в функции с логированием
@logger
def original_habr_parser():
    """Оригинальная версия парсера с логированием"""
    print("ОРИГИНАЛЬНАЯ ВЕРСИЯ ПАРСЕРА (с логированием)")
    print("=" * 80)

    # Определяем список ключевых слов:
    KEYWORDS = ['дизайн', 'фото', 'web', 'python']

    # Загружаем страницу с последними статьями
    response = requests.get('https://habr.com/ru/all/')
    response.raise_for_status()  # Проверяем успешность запроса

    # Создаем объект BeautifulSoup для парсинга HTML
    soup = BeautifulSoup(response.text, 'html.parser')

    # Находим все статьи на странице
    articles = soup.find_all('article')

    found_articles = []

    # Проходим по каждой статье
    for article in articles:
        # Извлекаем всю текстовую информацию из preview-информации статьи
        preview_text = article.get_text().lower()  # Приводим к нижнему регистру для поиска

        # Проверяем, содержит ли статья хотя бы одно ключевое слово
        if any(keyword.lower() in preview_text for keyword in KEYWORDS):
            # Извлекаем заголовок
            title_element = article.find('h2')
            title = title_element.text.strip() if title_element else 'Без заголовка'

            # Извлекаем ссылку на статью
            link_element = article.find('a', class_='tm-article-snippet__title-link')
            if link_element:
                link = 'https://habr.com' + link_element.get('href')
            else:
                link = 'Ссылка не найдена'

            # Извлекаем дату публикации
            time_element = article.find('time')
            date = time_element.get('title') if time_element else 'Дата не указана'

            # Сохраняем результат
            found_articles.append({
                'date': date,
                'title': title,
                'link': link
            })

    # Выводим результаты
    for article in found_articles:
        print(f"{article['date']} - {article['title']} - {article['link']}")

    print(f"\nНайдено статей: {len(found_articles)}")
    return len(found_articles)


if __name__ == "__main__":
    # Вариант 1: Запуск теста парсера
    print("ВАРИАНТ 1: ТЕСТИРОВАНИЕ ПАРСЕРА")
    print("=" * 80)

    # Запускаем тест
    test_result = test_habr_parser()

    # Показываем лог
    log_lines = show_log()

    print("\n" + "=" * 80)
    print(f"ИТОГ ТЕСТА:")
    print(f"- Найдено статей: {test_result}")
    print(f"- Записей в логе: {log_lines}")

    # Вариант 2: Оригинальный код с логированием
    print("\n\n" + "=" * 80)
    print("ВАРИАНТ 2: ОРИГИНАЛЬНЫЙ КОД С ЛОГИРОВАНИЕМ")
    print("=" * 80)

    # Очищаем лог для второго запуска
    if os.path.exists('habr_parser.log'):
        os.remove('habr_parser.log')

    # Запускаем оригинальную версию
    original_result = original_habr_parser()

    # Показываем лог
    show_log()

    print("\n" + "=" * 80)
    print(f"ИТОГ ОРИГИНАЛЬНОЙ ВЕРСИИ:")
    print(f"- Найдено статей: {original_result}")
    print("=" * 80)