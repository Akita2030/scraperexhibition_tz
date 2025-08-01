#!/usr/bin/env python3
"""
Тестовый скрипт для демонстрации работы парсера
"""

import pandas as pd
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def create_test_data():
    """Создание тестовых данных для демонстрации"""
    
    # Тестовые данные участников
    test_exhibitors = [
        {
            'Name': 'Siemens AG',
            'City': 'Munich',
            'Country': 'Germany',
            'Website': 'https://www.siemens.com',
            'Email': 'info@siemens.com'
        },
        {
            'Name': 'Bosch GmbH',
            'City': 'Stuttgart',
            'Country': 'Germany',
            'Website': 'https://www.bosch.com',
            'Email': 'contact@bosch.com'
        },
        {
            'Name': 'ABB Group',
            'City': 'Zurich',
            'Country': 'Switzerland',
            'Website': 'https://www.abb.com',
            'Email': 'info@abb.com'
        },
        {
            'Name': 'Schneider Electric',
            'City': 'Paris',
            'Country': 'France',
            'Website': 'https://www.schneider-electric.com',
            'Email': 'contact@schneider-electric.com'
        },
        {
            'Name': 'Eaton Corporation',
            'City': 'Dublin',
            'Country': 'Ireland',
            'Website': 'https://www.eaton.com',
            'Email': 'info@eaton.com'
        }
    ]
    
    # Тестовые данные контактов
    test_contacts = [
        {
            'Company': 'Siemens AG',
            'Full_Name': 'Dr. Roland Busch',
            'Position': 'CEO',
            'Email': 'roland.busch@siemens.com',
            'Source': 'LinkedIn - Siemens AG'
        },
        {
            'Company': 'Siemens AG',
            'Full_Name': 'Judith Wiese',
            'Position': 'HR Manager',
            'Email': 'judith.wiese@siemens.com',
            'Source': 'LinkedIn - Siemens AG'
        },
        {
            'Company': 'Bosch GmbH',
            'Full_Name': 'Stefan Hartung',
            'Position': 'CEO',
            'Email': 'stefan.hartung@bosch.com',
            'Source': 'LinkedIn - Bosch GmbH'
        },
        {
            'Company': 'ABB Group',
            'Full_Name': 'Björn Rosengren',
            'Position': 'CEO',
            'Email': 'bjorn.rosengren@abb.com',
            'Source': 'LinkedIn - ABB Group'
        },
        {
            'Company': 'Schneider Electric',
            'Full_Name': 'Jean-Pascal Tricoire',
            'Position': 'CEO',
            'Email': 'jean-pascal.tricoire@schneider-electric.com',
            'Source': 'LinkedIn - Schneider Electric'
        }
    ]
    
    return test_exhibitors, test_contacts

def save_test_data():
    """Сохранение тестовых данных в Excel"""
    try:
        exhibitors, contacts = create_test_data()
        
        with pd.ExcelWriter('test_exhibition_data.xlsx', engine='openpyxl') as writer:
            # Таблица участников
            df_exhibitors = pd.DataFrame(exhibitors)
            df_exhibitors.to_excel(writer, sheet_name='Exhibitors', index=False)
            logger.info(f"Сохранено {len(exhibitors)} тестовых участников")
            
            # Таблица контактов
            df_contacts = pd.DataFrame(contacts)
            df_contacts.to_excel(writer, sheet_name='Contacts', index=False)
            logger.info(f"Сохранено {len(contacts)} тестовых контактов")
        
        print("=" * 50)
        print("ТЕСТОВЫЕ ДАННЫЕ СОЗДАНЫ!")
        print("=" * 50)
        print("Файл: test_exhibition_data.xlsx")
        print()
        print("Структура данных:")
        print(f"- Участники: {len(exhibitors)} компаний")
        print(f"- Контакты: {len(contacts)} контактных лиц")
        print()
        
        return True
        
    except Exception as e:
        logger.error(f"Ошибка при создании тестовых данных: {e}")
        return False

def main():
    """Главная функция"""
    print("=" * 50)
    print("СОЗДАНИЕ ТЕСТОВЫХ ДАННЫХ")
    print("=" * 50)
    print("Создаем демонстрационные данные для парсера...")
    print()
    
    success = save_test_data()
    
    if success:
        print("Тестовые данные успешно созданы!")
        print("Можете использовать их для проверки формата Excel файла.")
    else:
        print("Ошибка при создании тестовых данных.")

if __name__ == "__main__":
    main() 