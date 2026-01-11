import os
import django
import random
from datetime import date, timedelta
from decimal import Decimal

# Настройка окружения Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rent_project.settings')
django.setup()

# Теперь — безопасно импортируем модели
from django.contrib.auth import get_user_model
from listings.models import Listing, Booking, HOUSING_TYPES

# Получаем кастомную модель пользователя
User = get_user_model()

# Константы для ролей (предполагаем: 1=Арендатор, 2=Арендодатель)
TENANT = 1
LANDLORD = 2

# Данные для генерации
CITIES = ["Москва", "Санкт-Петербург", "Казань", "Сочи", "Новосибирск"]
TITLES = ["Светлая квартира в центре", "Уютный лофт у парка", "Просторный дом с садом", "Квартира с видом на реку",
          "Студия рядом с метро"]
DESCRIPTIONS = [
    "Идеально подходит для молодой семьи или студентов. Полностью меблирована.",
    "Тихий район, отличное транспортное сообщение, свежий ремонт.",
    "Большая кухня, два санузла, собственное парковочное место.",
    "Сдается впервые, долгосрочно, без животных.",
    "Современный дизайн, все удобства, включая высокоскоростной интернет."
]
# Получаем ключи типов жилья (Предполагаем, что HOUSING_TYPES определен в listings.models.Listing)
# HOUSING_TYPES = [key for key, name in Listing.HOUSING_TYPES] 
HOUSING_TYPES = [key for key, name in HOUSING_TYPES]

def create_users(count=15):
    """Создает тестовых пользователей."""
    print("--- 1. Создание пользователей ---")

    # Удаляем старых тестовых пользователей, чтобы избежать дублирования
    User.objects.filter(email__contains='test_').delete()

    users = []

    for i in range(1, count + 1):
        is_landlord = (i % 2 == 0)  # Четные - Арендодатели, нечетные - Арендаторы
        role = LANDLORD if is_landlord else TENANT
        role_name = "арендодатель" if is_landlord else "арендатор"

        email = f"test_{role_name}_{i}@example.com"
        username = f"{role_name}_{i}"

        user = User.objects.create_user(
            email=email,
            username=username,
            password='testpassword123',  # Один простой пароль для всех
            role=role,
        )
        users.append(user)
        print(f"  Создан: {email} (Роль: {role_name.capitalize()})")

    print(f"Всего создано пользователей: {len(users)}")
    return users


def create_listings(users, count=20):
    """Создает тестовые объявления, привязанные к Арендодателям."""
    print("\n--- 2. Создание объявлений ---")

    # Удаляем старые тестовые объявления и бронирования
    Booking.objects.all().delete()
    Listing.objects.all().delete()

    landlords = [user for user in users if user.role == LANDLORD]
    if not landlords:
        print("Ошибка: Нет Арендодателей. Пропустите создание объявлений.")
        return []

    listings = []

    for i in range(1, count + 1):
        owner = random.choice(landlords)

        listing = Listing(
            owner=owner,
            title=random.choice(TITLES) + f" #{i}",
            description=random.choice(DESCRIPTIONS),
            city=random.choice(CITIES),
            district=f"Район {i}",
            price=Decimal(random.randint(15000, 150000)),
            rooms=random.randint(1, 4),
            housing_type=random.choice(HOUSING_TYPES),
            active=random.choice([True, True, True, False])  # Большинство активны
        )
        listings.append(listing)

    Listing.objects.bulk_create(listings)
    print(f"Всего создано объявлений: {len(listings)}")

    return Listing.objects.all()


def create_bookings(listings, users, count=10):
    """Создает тестовые бронирования."""
    print("\n--- 3. Создание бронирований ---")

    tenants = [user for user in users if user.role == TENANT]

    if not tenants or not listings:
        print("Недостаточно данных для создания бронирований. Пропущено.")
        return

    bookings = []
    today = date.today()

    for i in range(count):
        renter = random.choice(tenants)

        # Выбираем объявление, которое не принадлежит текущему арендатору
        eligible_listings = [l for l in listings if l.owner != renter]
        if not eligible_listings:
            continue

        listing = random.choice(eligible_listings)

        # Генерируем случайные даты бронирования
        start_date = today + timedelta(days=random.randint(5, 30))
        end_date = start_date + timedelta(days=random.randint(3, 14))

        # Расчёт общей стоимости
        days_amount = (end_date - start_date).days
        total_price = listing.price * days_amount

        # is_confirmed вместо status
        is_confirmed = random.choice([True, False])

        booking = Booking(
            listing=listing,
            guest=renter,             # ✔ правильное поле
            start_date=start_date,
            end_date=end_date,
            total_price=total_price,  # ✔ обязательное поле
            is_confirmed=is_confirmed # ✔ заменили status
        )
        bookings.append(booking)

    Booking.objects.bulk_create(bookings)
    print(f"Всего создано бронирований: {len(bookings)}")



if __name__ == '__main__':
    print("--- Запуск скрипта заполнения базы данных ---")

    # Шаг 1: Создание пользователей (минимум 15)
    test_users = create_users(count=15)

    if test_users:
        # Шаг 2: Создание объявлений (минимум 20)
        test_listings = create_listings(test_users, count=20)

        # Шаг 3: Создание бронирований (минимум 10)
        if test_listings:
            create_bookings(test_listings, test_users, count=10)

    print("\n--- Заполнение базы данных завершено! ---")
    print("Учетные данные для тестирования API:")
    print("  Роль: Арендатор (Tenant): test_арендатор_1@example.com")
    print("  Роль: Арендодатель (Landlord): test_арендодатель_2@example.com")
    print("  Пароль для всех: testpassword123")