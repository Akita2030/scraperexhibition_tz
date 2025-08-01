#!/usr/bin/env python3
"""
Обновленный скрипт запуска парсера выставок
Использует упрощенную версию без Selenium для обхода проблем с ChromeDriver
"""

import sys
import os
from simple_scraper import SimpleExhibitionScraper
import logging

def main():
    print("=" * 50)
    print("ПАРСЕР ВЫСТАВОК (УПРОЩЕННАЯ ВЕРСИЯ)")
    print("=" * 50)
    print("Используется версия без Selenium для обхода проблем с ChromeDriver")
    print("Начинаем парсинг выставок ELTEFA и IHM...")
    print()
    
    try:
        # Создание и запуск упрощенного парсера
        scraper = SimpleExhibitionScraper()
        scraper.run()
        
        print()
        print("=" * 50)
        print("ПАРСИНГ ЗАВЕРШЕН!")
        print("=" * 50)
        print("Результаты сохранены в файл: exhibition_data.xlsx")
        print()
        print("Структура файла:")
        print("- Лист 'Exhibitors': информация об участниках")
        print("- Лист 'Contacts': контактные лица компаний")
        print()
        print("Особенности упрощенной версии:")
        print("- Использует только requests и BeautifulSoup")
        print("- Не требует ChromeDriver")
        print("- Работает быстрее и стабильнее")
        print("- Может извлекать меньше данных, но более надежно")
        print()
        
    except KeyboardInterrupt:
        print("\nПарсинг прерван пользователем")
        sys.exit(1)
    except Exception as e:
        print(f"\nОшибка при выполнении парсинга: {e}")
        print("Проверьте подключение к интернету и попробуйте снова")
        sys.exit(1)

if __name__ == "__main__":
    main() 