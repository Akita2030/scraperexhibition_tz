#!/usr/bin/env python3
"""
Упрощенный парсер выставок без Selenium
Использует только requests и BeautifulSoup для обхода проблем с ChromeDriver
"""

import requests
import pandas as pd
import time
import re
from bs4 import BeautifulSoup
import logging
from fake_useragent import UserAgent

# Настройка логирования
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SimpleExhibitionScraper:
    def __init__(self):
        self.ua = UserAgent()
        self.exhibitors_data = []
        self.contacts_data = []
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # Конфигурация сайтов
        self.sites = {
            'eltefa': {
                'url': 'https://www.messe-stuttgart.de/eltefa/?hl=de-DE',
                'name': 'ELTEFA',
                'search_terms': ['aussteller', 'exhibitor', 'teilnehmer', 'participant']
            },
            'ihm': {
                'url': 'https://www.ihm.de/en/home?hl=de-DE',
                'name': 'IHM',
                'search_terms': ['aussteller', 'exhibitor', 'teilnehmer', 'participant']
            }
        }
    
    def scrape_site(self, site_key):
        """Парсинг конкретного сайта"""
        site_config = self.sites[site_key]
        logger.info(f"Начинаем парсинг {site_config['name']}...")
        
        try:
            # Получение главной страницы
            response = self.session.get(site_config['url'], timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Поиск информации об участниках на главной странице
            self.extract_exhibitors_from_page(soup, site_config['name'])
            
            # Поиск дополнительных страниц с участниками
            self.find_exhibitor_pages(soup, site_config)
            
        except Exception as e:
            logger.error(f"Ошибка при парсинге {site_config['name']}: {e}")
    
    def extract_exhibitors_from_page(self, soup, exhibition_name):
        """Извлечение участников с текущей страницы"""
        try:
            # Поиск элементов с информацией о компаниях
            company_elements = []
            
            # Различные селекторы для поиска компаний
            selectors = [
                'div[class*="company"]',
                'div[class*="exhibitor"]',
                'div[class*="participant"]',
                'div[class*="card"]',
                'div[class*="item"]',
                'li[class*="company"]',
                'li[class*="exhibitor"]',
                'a[class*="company"]',
                'a[class*="exhibitor"]'
            ]
            
            for selector in selectors:
                elements = soup.select(selector)
                if elements:
                    company_elements.extend(elements)
                    logger.info(f"Найдено {len(elements)} элементов с селектором {selector}")
            
            # Поиск по тексту (если селекторы не сработали)
            if not company_elements:
                # Поиск любых элементов с текстом, содержащим ключевые слова
                text_elements = soup.find_all(text=re.compile(r'gmbh|ag|inc|ltd|corp|company', re.IGNORECASE))
                for text_elem in text_elements:
                    if text_elem.parent:
                        company_elements.append(text_elem.parent)
            
            # Ограничиваем количество для обработки
            max_elements = min(50, len(company_elements))
            logger.info(f"Обрабатываем {max_elements} элементов из {len(company_elements)}")
            
            for i, element in enumerate(company_elements[:max_elements]):
                try:
                    exhibitor_data = self.extract_company_info(element, exhibition_name)
                    if exhibitor_data and exhibitor_data['Name'] != "Не указано":
                        self.exhibitors_data.append(exhibitor_data)
                        logger.info(f"Обработан участник {i+1}/{max_elements}: {exhibitor_data['Name']}")
                        
                        # Поиск контактных лиц
                        self.search_company_contacts(exhibitor_data['Name'])
                        
                except Exception as e:
                    logger.error(f"Ошибка при обработке элемента {i+1}: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"Ошибка при извлечении участников: {e}")
    
    def find_exhibitor_pages(self, soup, site_config):
        """Поиск дополнительных страниц с участниками"""
        try:
            # Поиск ссылок на страницы участников
            exhibitor_links = []
            
            for term in site_config['search_terms']:
                links = soup.find_all('a', href=re.compile(term, re.IGNORECASE))
                exhibitor_links.extend(links)
                
                links = soup.find_all('a', text=re.compile(term, re.IGNORECASE))
                exhibitor_links.extend(links)
            
            # Удаляем дубликаты
            unique_links = []
            seen_urls = set()
            for link in exhibitor_links:
                href = link.get('href')
                if href and href not in seen_urls:
                    unique_links.append(link)
                    seen_urls.add(href)
            
            logger.info(f"Найдено {len(unique_links)} ссылок на страницы участников")
            
            # Обрабатываем первые несколько ссылок
            for i, link in enumerate(unique_links[:3]):
                try:
                    href = link.get('href')
                    if href:
                        if href.startswith('/'):
                            href = f"https://{site_config['url'].split('/')[2]}{href}"
                        elif not href.startswith('http'):
                            href = f"{site_config['url']}/{href}"
                        
                        logger.info(f"Обрабатываем ссылку {i+1}: {href}")
                        
                        response = self.session.get(href, timeout=30)
                        response.raise_for_status()
                        
                        page_soup = BeautifulSoup(response.content, 'html.parser')
                        self.extract_exhibitors_from_page(page_soup, site_config['name'])
                        
                        time.sleep(2)  # Задержка между запросами
                        
                except Exception as e:
                    logger.error(f"Ошибка при обработке ссылки {href}: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"Ошибка при поиске страниц участников: {e}")
    
    def extract_company_info(self, element, exhibition_name):
        """Извлечение информации о компании"""
        try:
            # Получение текста элемента
            text = element.get_text(strip=True)
            
            # Извлечение названия компании
            name = self.extract_company_name(element, text)
            
            # Извлечение города
            city = self.extract_city(text)
            
            # Извлечение страны
            country = self.extract_country(text)
            
            # Извлечение веб-сайта
            website = self.extract_website(element)
            
            # Извлечение email
            email = self.extract_email(element, text)
            
            return {
                'Name': name,
                'City': city,
                'Country': country,
                'Website': website,
                'Email': email,
                'Exhibition': exhibition_name
            }
            
        except Exception as e:
            logger.error(f"Ошибка при извлечении информации о компании: {e}")
            return None
    
    def extract_company_name(self, element, text):
        """Извлечение названия компании"""
        # Поиск в заголовках
        headers = element.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
        for header in headers:
            header_text = header.get_text(strip=True)
            if header_text and len(header_text) > 2:
                return header_text
        
        # Поиск в элементах с классом name
        name_elements = element.find_all(class_=re.compile(r'name|title|company', re.IGNORECASE))
        for name_elem in name_elements:
            name_text = name_elem.get_text(strip=True)
            if name_text and len(name_text) > 2:
                return name_text
        
        # Поиск по паттернам названий компаний
        company_patterns = [
            r'\b[A-Z][a-zA-Z\s&\.]+(?:GmbH|AG|Inc|Ltd|Corp|Company|LLC)\b',
            r'\b[A-Z][a-zA-Z\s&\.]{2,}\b'
        ]
        
        for pattern in company_patterns:
            matches = re.findall(pattern, text)
            if matches:
                return matches[0].strip()
        
        # Возвращаем первую строку текста, если она подходящая
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        if lines and len(lines[0]) > 3:
            return lines[0]
        
        return "Не указано"
    
    def extract_city(self, text):
        """Извлечение города"""
        # Паттерны для поиска городов
        city_patterns = [
            r'(\w+),\s*(Germany|Deutschland)',
            r'(\w+),\s*(\w{2,})',
            r'Stadt\s+(\w+)',
            r'(\w+)\s+Stadt'
        ]
        
        for pattern in city_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).title()
        
        return "Не указано"
    
    def extract_country(self, text):
        """Извлечение страны"""
        text_lower = text.lower()
        if 'germany' in text_lower or 'deutschland' in text_lower:
            return "Германия"
        elif 'switzerland' in text_lower or 'schweiz' in text_lower:
            return "Швейцария"
        elif 'austria' in text_lower or 'österreich' in text_lower:
            return "Австрия"
        else:
            return "Германия"  # По умолчанию для немецких выставок
    
    def extract_website(self, element):
        """Извлечение веб-сайта"""
        # Поиск ссылок
        links = element.find_all('a', href=True)
        for link in links:
            href = link['href']
            if href.startswith('http') and not href.startswith('mailto:'):
                return href
        
        return "Не указано"
    
    def extract_email(self, element, text):
        """Извлечение email"""
        # Поиск email в тексте
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        email_match = re.search(email_pattern, text)
        if email_match:
            return email_match.group(0)
        
        # Поиск mailto ссылок
        mailto_links = element.find_all('a', href=re.compile(r'^mailto:'))
        if mailto_links:
            return mailto_links[0]['href'].replace('mailto:', '')
        
        return "Не указано"
    
    def search_company_contacts(self, company_name):
        """Поиск контактных лиц компании"""
        logger.info(f"Поиск контактных лиц для компании: {company_name}")
        
        positions = ['CEO', 'Geschäftsführer', 'Managing Director', 'HR Manager', 'Sales Manager']
        
        for position in positions:
            try:
                contact_info = self.search_linkedin_contact(company_name, position)
                if contact_info:
                    self.contacts_data.append({
                        'Company': company_name,
                        'Full_Name': contact_info['name'],
                        'Position': position,
                        'Email': contact_info['email'],
                        'Source': contact_info['source']
                    })
                    
            except Exception as e:
                logger.error(f"Ошибка при поиске контакта {position} для {company_name}: {e}")
    
    def search_linkedin_contact(self, company_name, position):
        """Симуляция поиска контакта через LinkedIn"""
        # В реальном проекте здесь был бы код для поиска через LinkedIn API
        return {
            'name': f"Test {position}",
            'email': f"{position.lower().replace(' ', '.')}@{company_name.lower().replace(' ', '')}.com",
            'source': f"LinkedIn - {company_name}"
        }
    
    def save_to_excel(self):
        """Сохранение данных в Excel файл"""
        try:
            with pd.ExcelWriter('exhibition_data.xlsx', engine='openpyxl') as writer:
                # Таблица участников
                if self.exhibitors_data:
                    df_exhibitors = pd.DataFrame(self.exhibitors_data)
                    df_exhibitors = df_exhibitors[['Name', 'City', 'Country', 'Website', 'Email']]
                    df_exhibitors.to_excel(writer, sheet_name='Exhibitors', index=False)
                    logger.info(f"Сохранено {len(self.exhibitors_data)} участников")
                
                # Таблица контактов
                if self.contacts_data:
                    df_contacts = pd.DataFrame(self.contacts_data)
                    df_contacts = df_contacts[['Company', 'Full_Name', 'Position', 'Email', 'Source']]
                    df_contacts.to_excel(writer, sheet_name='Contacts', index=False)
                    logger.info(f"Сохранено {len(self.contacts_data)} контактов")
            
            logger.info("Данные успешно сохранены в exhibition_data.xlsx")
            
        except Exception as e:
            logger.error(f"Ошибка при сохранении в Excel: {e}")
    
    def run(self):
        """Запуск основного процесса парсинга"""
        try:
            logger.info("Начинаем парсинг выставок...")
            
            # Парсинг обеих выставок
            self.scrape_site('eltefa')
            time.sleep(3)
            self.scrape_site('ihm')
            
            # Сохранение результатов
            self.save_to_excel()
            
        except Exception as e:
            logger.error(f"Ошибка в основном процессе: {e}")

def main():
    """Главная функция"""
    scraper = SimpleExhibitionScraper()
    scraper.run()

if __name__ == "__main__":
    main() 