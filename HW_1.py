from collections import UserDict
import re
from datetime import datetime, timedelta
import json
import os

class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

class Birthday(Field):
    def __init__(self, value):
        try:
            # Перевірка коректності даних та перетворення рядка на об'єкт datetime
            if isinstance(value, str):
                self.date = datetime.strptime(value, "%d.%m.%Y").date()
                super().__init__(value)
            else:
                raise ValueError("Birthday must be a string in DD.MM.YYYY format")
        except ValueError:
            raise ValueError("Неправильний формат дати. Використовуйте ДД.ММ.РРРР")


class Name(Field):
    pass

class Phone(Field):
    def __init__(self, value):
        self.validate(value)
        super().__init__(value)

    @staticmethod
    def validate(value):
        digits = re.sub(r'\D', '', value)
        if len(digits) != 10:
            raise ValueError("Номер телефону повинен містити рівно 10 цифр.")

class Email(Field):
    pass

class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.birthday = None
        self.phones = []
        self.email = None

    def add_phone(self, phone):
        self.phones.append(phone)

    def remove_phone(self, phone_value):
        self.phones = [p for p in self.phones if p.value != phone_value]

    def edit_phone(self, old_value, new_value):
        for idx, phone in enumerate(self.phones):
            if phone.value == old_value:
                self.phones[idx] = Phone(new_value)
                return True
        return False

    def find_phone(self, phone_value):
        return next((p for p in self.phones if p.value == phone_value), None)

    def add_birthday(self, birthday):
        """Додає день народження до контакту"""
        self.birthday = Birthday(birthday)

    def __str__(self):
        birthday_str = f", birthday: {self.birthday.value}" if self.birthday else ""
        return f"Contact name: {self.name.value}, phones: {'; '.join(p.value for p in self.phones)}, email: {self.email.value if self.email else 'N/A'}{birthday_str}"

class AddressBook(UserDict):
    def add_record(self, record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

    def delete(self, name):
        return self.data.pop(name, None)

    def address_records(self):
        return self.data.values()

    def save_to_file(self, filename="addressbook.json"):
        """Зберігає адресну книгу у JSON файл"""
        try:
            # Конвертуємо дані в JSON-сумісний формат
            json_data = {"contacts": []}
            for name, record in self.data.items():
                contact_data = {
                    "name": record.name.value,
                    "phones": [phone.value for phone in record.phones],
                    "email": record.email.value if record.email else None,
                    "birthday": record.birthday.value if record.birthday else None
                }
                json_data["contacts"].append(contact_data)
            
            with open(filename, 'w', encoding='utf-8') as file:
                json.dump(json_data, file, ensure_ascii=False, indent=2)
            return f"Адресну книгу збережено у файл {filename}"
        except Exception as e:
            return f"Помилка збереження: {str(e)}"

    def load_from_file(self, filename="addressbook.json"):
        """Завантажує адресну книгу з JSON файлу"""
        try:
            if os.path.exists(filename):
                with open(filename, 'r', encoding='utf-8') as file:
                    json_data = json.load(file)
                
                # Очищуємо поточні дані
                self.data.clear()
                
                # Завантажуємо контакти з JSON
                for contact_data in json_data.get("contacts", []):
                    record = Record(contact_data["name"])
                    
                    # Додаємо телефони
                    for phone in contact_data.get("phones", []):
                        if phone:  # Перевіряємо, що телефон не пустий
                            record.add_phone(Phone(phone))
                    
                    # Додаємо email якщо є
                    if contact_data.get("email"):
                        record.email = Email(contact_data["email"])
                    
                    # Додаємо день народження якщо є
                    if contact_data.get("birthday"):
                        record.add_birthday(contact_data["birthday"])
                    
                    self.data[record.name.value] = record
                
                return f"Адресну книгу завантажено з файлу {filename}"
            else:
                return f"Файл {filename} не знайдено"
        except Exception as e:
            return f"Помилка завантаження: {str(e)}"

    def get_upcoming_birthdays(self):
        """Повертає список користувачів, яких потрібно привітати з днем народження наступного тижня"""
        today = datetime.today().date()
        next_week = today + timedelta(days=7)
        upcoming_birthdays = []
        
        for record in self.data.values():
            if record.birthday:
                # Отримуємо дату народження
                birthday_date = record.birthday.date
                # Переносимо день народження на поточний рік
                birthday_this_year = birthday_date.replace(year=today.year)
                
                # Якщо день народження вже минув цього року, переносимо на наступний рік
                if birthday_this_year < today:
                    birthday_this_year = birthday_date.replace(year=today.year + 1)
                
                # Перевіряємо чи припадає день народження на наступний тиждень
                if today <= birthday_this_year <= next_week:
                    # Якщо день народження припадає на вихідні (субота або неділя),
                    # переносимо привітання на понеділок
                    congratulation_date = birthday_this_year
                    if birthday_this_year.weekday() >= 5:  # 5 = субота, 6 = неділя
                        days_until_monday = 7 - birthday_this_year.weekday()
                        congratulation_date = birthday_this_year + timedelta(days=days_until_monday)
                    
                    upcoming_birthdays.append({
                        "name": record.name.value,
                        "congratulation_date": congratulation_date.strftime("%Y.%m.%d")
                    })
        
        # Сортуємо за датою привітання
        upcoming_birthdays.sort(key=lambda x: x["congratulation_date"])
        return upcoming_birthdays

# # Приклад використання:
# book = AddressBook()

# # Створення запису для John Doe з двома номерами телефонів та днем народження
# record = Record("John Doe")
# record.add_phone(Phone("1234567890"))
# record.add_phone(Phone("9876543210"))
# record.email = Email("john.doe@example.com")
# record.add_birthday("15.11.1985")  # Додаємо день народження
# book.add_record(record)

# # Створення та додавання нового запису для Jane Smith
# record = Record("Jane Smith")
# record.add_phone(Phone("1122334455"))
# record.email = Email("jane.smith@example.com")
# record.add_birthday("07.11.1990")  # Додаємо день народження
# book.add_record(record)

# # Створення та додавання нового запису для Alice Johnson
# record = Record("Alice Johnson")
# record.add_phone(Phone("5566778899"))
# record.email = Email("alice.johnson@example.com")
# record.add_birthday("03.11.1988")  # Додаємо день народження
# book.add_record(record)

# # Виведення всіх записів у книзі
# for record in book.address_records():
#     print(record)

# # Знаходження та редагування телефону для John Doe
# john_record = book.find("John Doe")
# if john_record:
#     john_record.edit_phone("1234567890", "1111111111")
#     print(f"Updated John Doe's phone: {john_record}")

# # Пошук конкретного телефону у записі Jane Smith
# jane_record = book.find("Jane Smith")
# if jane_record:
#     jane_phone = jane_record.find_phone("1122334455")
#     if jane_phone:
#         print(f"Found Jane Smith's phone: {jane_phone}")

# # Пошук конкретного телефону у записі John Doe
# john_record = book.find("John Doe")
# if john_record:
#     found_phone = john_record.find_phone("9876543210")
#     print(f"{john_record.name}: {found_phone}")

# # Перевірка функції get_upcoming_birthdays
# print("\nUpcoming birthdays:")
# upcoming = book.get_upcoming_birthdays()
# for birthday_info in upcoming:
#     print(f"{birthday_info['name']}: {birthday_info['congratulation_date']}")

# # Видалення запису Jane Smith з адресної книги
# deleted_record = book.delete("Jane Smith")
# if deleted_record:
#     print(f"\nDeleted record: {deleted_record.name}")

# Функції бота для роботи з AddressBook
def input_error(func):
    """Декоратор для обробки помилок введення"""
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            return f"Помилка: {str(e)}"
        except KeyError:
            return "Помилка: Контакт не знайдено."
        except IndexError:
            return "Помилка: Неправильний формат команди."
        except Exception as e:
            return f"Помилка: {str(e)}"
    return inner

@input_error
def add_contact(args, book: AddressBook):
    """Додає новий контакт або телефон до існуючого"""
    name, phone, *_ = args
    record = book.find(name)
    message = "Контакт оновлено."
    if record is None:
        record = Record(name)
        message = "Контакт додано."
    if phone:
        # Спочатку валідуємо телефон, потім додаємо запис
        phone_obj = Phone(phone)  # Це викличе виключення якщо телефон невалідний
        if record not in book.data.values():
            book.add_record(record)
        record.add_phone(phone_obj)
    # Автоматично зберігаємо після додавання
    book.save_to_file()
    return message

@input_error
def change_contact(args, book: AddressBook):
    """Змінює номер телефону існуючого контакту"""
    name, old_phone, new_phone = args
    record = book.find(name)
    if record:
        if record.edit_phone(old_phone, new_phone):
            book.save_to_file()  # Автоматично зберігаємо
            return f"Телефон оновлено для {name}."
        else:
            return f"Телефон {old_phone} не знайдено для {name}."
    else:
        raise KeyError

@input_error
def change_first_phone(args, book: AddressBook):
    """Змінює перший телефон контакту (зручна команда з 2 параметрами)"""
    name, new_phone = args
    record = book.find(name)
    if record:
        if record.phones:
            old_phone = record.phones[0].value  # Беремо перший телефон
            if record.edit_phone(old_phone, new_phone):
                book.save_to_file()  # Автоматично зберігаємо
                return f"Перший телефон оновлено для {name}: {old_phone} → {new_phone}."
            else:
                return f"Помилка при оновленні телефону для {name}."
        else:
            return f"У контакту {name} немає телефонів для зміни."
    else:
        raise KeyError

@input_error
def show_phone(args, book: AddressBook):
    """Показує телефони контакту"""
    name = args[0]
    record = book.find(name)
    if record:
        if record.phones:
            phones = '; '.join(phone.value for phone in record.phones)
            return f"{name}: {phones}"
        else:
            return f"У {name} немає телефонів."
    else:
        raise KeyError

@input_error
def show_all(book: AddressBook):
    """Показує всі контакти з файлу"""
    # Завантажуємо найновіші дані з файлу
    book.load_from_file()
    if not book.data:
        return "Контакти не знайдено."
    result = []
    for record in book.address_records():
        result.append(str(record))
    return '\n'.join(result)

@input_error
def add_birthday(args, book: AddressBook):
    """Додає день народження до контакту"""
    name, birthday = args
    record = book.find(name)
    if record:
        record.add_birthday(birthday)
        book.save_to_file()  # Автоматично зберігаємо
        return f"День народження додано для {name}."
    else:
        raise KeyError

@input_error
def show_birthday(args, book: AddressBook):
    """Показує день народження контакту"""
    name = args[0]
    record = book.find(name)
    if record and record.birthday:
        return f"День народження {name}: {record.birthday.value}"
    elif record:
        return f"День народження для {name} не встановлено."
    else:
        raise KeyError

@input_error
def birthdays(args, book: AddressBook):
    """Показує найближчі дні народження"""
    upcoming = book.get_upcoming_birthdays()
    if not upcoming:
        return "Немає днів народження на наступному тижні."
    
    result = ["Найближчі дні народження:"]
    for birthday_info in upcoming:
        result.append(f"{birthday_info['name']}: {birthday_info['congratulation_date']}")
    return '\n'.join(result)

@input_error
def add_email(args, book: AddressBook):
    """Додає або змінює email контакту"""
    name, email = args
    record = book.find(name)
    if record:
        record.email = Email(email)
        book.save_to_file()  # Автоматично зберігаємо
        return f"Email додано для {name}."
    else:
        raise KeyError

@input_error
def show_email(args, book: AddressBook):
    """Показує email контакту"""
    name = args[0]
    record = book.find(name)
    if record and record.email:
        return f"Email {name}: {record.email.value}"
    elif record:
        return f"Email для {name} не встановлено."
    else:
        raise KeyError

@input_error
def remove_phone(args, book: AddressBook):
    """Видаляє телефон контакту"""
    name, phone = args
    record = book.find(name)
    if record:
        old_phones_count = len(record.phones)
        record.remove_phone(phone)
        if len(record.phones) < old_phones_count:
            book.save_to_file()  # Автоматично зберігаємо
            return f"Телефон {phone} видалено для {name}."
        else:
            return f"Телефон {phone} не знайдено для {name}."
    else:
        raise KeyError

@input_error
def delete_contact(args, book: AddressBook):
    """Видаляє контакт повністю"""
    name = args[0]
    record = book.delete(name)
    if record:
        book.save_to_file()  # Автоматично зберігаємо
        return f"Контакт {name} видалено."
    else:
        return f"Контакт {name} не знайдено."

@input_error
def add_full_contact(args, book: AddressBook):
    """Додає повний контакт з усіма даними: ім'я, телефон, email, день народження"""
    if len(args) < 2:
        return "Помилка: Мінімум потрібно ім'я та телефон. Формат: ім'я телефон [email] [день_народження]"
    
    name = args[0]
    phone = args[1]
    email = args[2] if len(args) > 2 and args[2].lower() not in ['none', 'null', '-'] else None
    birthday = args[3] if len(args) > 3 and args[3].lower() not in ['none', 'null', '-'] else None
    
    # Перевіряємо, чи існує контакт
    record = book.find(name)
    if record:
        return f"Контакт {name} вже існує. Використовуйте інші команди для оновлення."
    
    # Створюємо новий контакт
    record = Record(name)
    
    # Додаємо телефон (обов'язковий)
    try:
        record.add_phone(Phone(phone))
    except ValueError as e:
        return f"Помилка телефону: {str(e)}"
    
    # Додаємо email якщо вказано
    if email:
        try:
            record.email = Email(email)
        except ValueError as e:
            return f"Помилка email: {str(e)}"
    
    # Додаємо день народження якщо вказано
    if birthday:
        try:
            record.add_birthday(birthday)
        except ValueError as e:
            return f"Помилка дня народження: {str(e)}"
    
    # Зберігаємо контакт
    book.add_record(record)
    book.save_to_file()  # Автоматично зберігаємо
    
    # Формуємо повідомлення про результат
    result = [f"Повний контакт {name} створено:"]
    result.append(f"Телефон: {phone}")
    if email:
        result.append(f"Email: {email}")
    if birthday:
        result.append(f"День народження: {birthday}")

    return '\n'.join(result)

def parse_input(user_input):
    """Парсить введення користувача"""
    cmd, *args = user_input.split()
    cmd = cmd.strip().lower()
    return cmd, *args

def main():
    """Головна функція бота"""
    book = AddressBook()
    # Завантажуємо існуючі контакти з файлу при запуску
    load_result = book.load_from_file()
    print("Ласкаво просимо до бота-асистента!")
    print(load_result)
    
    while True:
        user_input = input("Введіть команду: ")
        command, *args = parse_input(user_input)
        
        # Підтримка як українських, так і англійських команд для зворотної сумісності
        if command in ["закрити", "вихід", "close", "exit"]:
            print("До побачення!")
            break
        elif command in ["привіт", "hello"]:
            print("Як я можу вам допомогти?")
        elif command in ["додати", "add"]:
            print(add_contact(args, book))
        elif command in ["змінити", "change"]:
            print(change_contact(args, book))
        elif command in ["змінити-перший", "change-first"]:
            print(change_first_phone(args, book))
        elif command in ["телефон", "phone"]:
            print(show_phone(args, book))
        elif command in ["всі", "all"]:
            print(show_all(book))
        elif command in ["додати-день-народження", "add-birthday"]:
            print(add_birthday(args, book))
        elif command in ["показати-день-народження", "show-birthday"]:
            print(show_birthday(args, book))
        elif command in ["дні-народження", "birthdays"]:
            print(birthdays(args, book))
        elif command in ["додати-пошту", "add-email"]:
            print(add_email(args, book))
        elif command in ["показати-пошту", "show-email"]:
            print(show_email(args, book))
        elif command in ["видалити-телефон", "remove-phone"]:
            print(remove_phone(args, book))
        elif command in ["видалити-контакт", "delete-contact"]:
            print(delete_contact(args, book))
        elif command in ["створити-контакт", "create-contact", "повний-контакт", "full-contact"]:
            print(add_full_contact(args, book))
        else:
            print("Неправильна команда. Доступні команди:")
            print("привіт, додати, створити-контакт, змінити, змінити-перший, телефон, всі,")
            print("додати-день-народження, показати-день-народження, дні-народження,")
            print("додати-пошту, показати-пошту, видалити-телефон, видалити-контакт,")
            print("закрити, вихід")

if __name__ == "__main__":
    print("Running bot demo...")
    main()