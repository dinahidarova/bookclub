from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from catalog.models import Genre, Book, Review, BookRequest


class Command(BaseCommand):
    help = 'Заполняет БД демо-данными для книжного клуба'

    def handle(self, *args, **kwargs):
        # ========== 1. Пользователи ==========
        users_data = [
            ('alice', 'alice@example.com', 'AliceBook2026!'),
            ('bob', 'bob@example.com', 'BobBook2026!'),
            ('charlie', 'charlie@example.com', 'CharlieBook2026!'),
            ('diana', 'diana@example.com', 'DianaBook2026!'),
        ]
        users = {}
        for username, email, password in users_data:
            user, created = User.objects.get_or_create(
                username=username, defaults={'email': email}
            )
            if created:
                user.set_password(password)
                user.save()
                self.stdout.write(self.style.SUCCESS(f'Создан: {username} / {password}'))
            else:
                self.stdout.write(f'Уже есть: {username}')
            users[username] = user

        # ========== 2. Жанры ==========
        genres = {}
        for name in ['Роман', 'Детектив', 'Фантастика', 'Классика',
                     'Фэнтези', 'Поэзия', 'Нон-фикшн']:
            g, _ = Genre.objects.get_or_create(name=name)
            genres[name] = g
        self.stdout.write(self.style.SUCCESS(f'Жанров: {Genre.objects.count()}'))

        # ========== 3. Книги ==========
        books_data = [
            ('alice', 'Мастер и Маргарита', 'Михаил Булгаков',
             ['Роман', 'Классика', 'Фэнтези'],
             'Роман о дьяволе, посетившем Москву 1930-х, и о любви Мастера и Маргариты.',
             'good'),
            ('alice', 'Преступление и наказание', 'Фёдор Достоевский',
             ['Роман', 'Классика'],
             'История бывшего студента Раскольникова, решившегося на убийство ради идеи.',
             'used'),
            ('alice', '1984', 'Джордж Оруэлл',
             ['Фантастика', 'Классика'],
             'Антиутопия о тоталитарном обществе, где Большой Брат следит за каждым.',
             'good'),
            ('bob', 'Гарри Поттер и философский камень', 'Дж. К. Роулинг',
             ['Фэнтези'],
             'Первая книга о юном волшебнике Гарри Поттере и его поступлении в Хогвартс.',
             'new'),
            ('bob', 'Дюна', 'Фрэнк Герберт',
             ['Фантастика'],
             'Эпическая сага о пустынной планете Арракис, специи и борьбе великих домов.',
             'good'),
            ('bob', 'Убийство в «Восточном экспрессе»', 'Агата Кристи',
             ['Детектив'],
             'Эркюль Пуаро расследует убийство в застрявшем поезде.',
             'good'),
            ('charlie', 'Тень горы', 'Грегори Дэвид Робертс',
             ['Роман'],
             'Продолжение «Шантарама». Лин и его друзья снова в Бомбее.',
             'used'),
            ('charlie', 'Sapiens. Краткая история человечества', 'Юваль Ной Харари',
             ['Нон-фикшн'],
             'Как Homo sapiens стал доминирующим видом на планете.',
             'new'),
            ('charlie', 'Сто лет одиночества', 'Габриэль Гарсиа Маркес',
             ['Роман', 'Классика'],
             'История семьи Буэндиа в городе Макондо. Магический реализм.',
             'good'),
            ('diana', 'Цветы для Элджернона', 'Дэниел Киз',
             ['Фантастика', 'Роман'],
             'Умственно отсталый Чарли становится гением после эксперимента.',
             'good'),
            ('diana', 'Пикник на обочине', 'Аркадий и Борис Стругацкие',
             ['Фантастика'],
             'Сталкер Рэдрик Шухарт ищет Золотой шар в Зоне.',
             'used'),
            ('diana', 'Стихотворения и поэмы', 'Сергей Есенин',
             ['Поэзия', 'Классика'],
             'Сборник лирики Есенина: от ранних деревенских мотивов до поздних.',
             'good'),
        ]

        for owner_name, title, author, genre_list, description, condition in books_data:
            owner = users[owner_name]
            book, created = Book.objects.get_or_create(
                title=title, author=author,
                defaults={
                    'owner': owner, 'description': description,
                    'condition': condition, 'available': True,
                }
            )
            if created:
                for g_name in genre_list:
                    book.genre.add(genres[g_name])
                self.stdout.write(self.style.SUCCESS(f'Книга: «{title}» ({owner_name})'))
        self.stdout.write(self.style.SUCCESS(f'Всего книг: {Book.objects.count()}'))

        # ========== 4. Отзывы ==========
        reviews_data = [
            ('bob', 'Мастер и Маргарита', 5, 'Читал впервые в 20 лет — до сих пор под впечатлением.'),
            ('charlie', 'Мастер и Маргарита', 5, 'Кот Бегемот — лучший персонаж мировой литературы.'),
            ('diana', 'Мастер и Маргарита', 4, 'Первая половина тяжёлая, но вторая — не отпускает.'),
            ('alice', '1984', 5, 'Каждый раз нахожу что-то новое. Новояз, двоймыслие — всё здесь.'),
            ('charlie', '1984', 5, 'Обязательна к прочтению. Особенно сейчас.'),
            ('alice', 'Гарри Поттер и философский камень', 4, 'Тёплая книга детства.'),
            ('diana', 'Гарри Поттер и философский камень', 5, 'С неё началась моя любовь к чтению.'),
            ('bob', 'Дюна', 5, 'Мир Арракиса продуман до мельчайших деталей.'),
            ('diana', 'Цветы для Элджернона', 5, 'Плакала в конце. Очень сильная книга.'),
            ('charlie', 'Сто лет одиночества', 4, 'Потом не могла оторваться.'),
        ]
        for reviewer_name, book_title, rating, comment in reviews_data:
            reviewer = users[reviewer_name]
            try:
                book = Book.objects.get(title=book_title)
            except Book.DoesNotExist:
                continue
            Review.objects.get_or_create(
                user=reviewer, book=book,
                defaults={'rating': rating, 'comment': comment, 'is_approved': True}
            )
        self.stdout.write(self.style.SUCCESS(f'Отзывов: {Review.objects.count()}'))

        # ========== 5. Заявки ==========
        # bob взял у alice «Преступление и наказание» — одобрена
        book1 = Book.objects.get(title='Преступление и наказание')
        req1, created = BookRequest.objects.get_or_create(
            requester=users['bob'], book=book1,
            defaults={
                'status': 'approved',
                'message': 'Привет! Хочу перечитать, верну через 2 недели.',
                'approved_at': timezone.now(),
            }
        )
        if created:
            book1.available = False
            book1.save()
            self.stdout.write(self.style.SUCCESS(f'Заявка: bob → «{book1.title}» (одобрена)'))

        # charlie просит у bob «Дюна» — ожидает
        book2 = Book.objects.get(title='Дюна')
        BookRequest.objects.get_or_create(
            requester=users['charlie'], book=book2,
            defaults={
                'status': 'pending',
                'message': 'Можно взять на месяц?',
            }
        )

        # diana просит у charlie «Сто лет одиночества» — ожидает
        book3 = Book.objects.get(title='Сто лет одиночества')
        BookRequest.objects.get_or_create(
            requester=users['diana'], book=book3,
            defaults={
                'status': 'pending',
                'message': 'Давно хотела прочитать, можно?',
            }
        )
        self.stdout.write(self.style.SUCCESS(f'Заявок: {BookRequest.objects.count()}'))

        # ========== Итог ==========
        self.stdout.write('\n' + '=' * 50)
        self.stdout.write(self.style.SUCCESS('БАЗА ЗАПОЛНЕНА'))
        self.stdout.write('=' * 50)
        self.stdout.write(f'Пользователей: {User.objects.count()}')
        self.stdout.write(f'Жанров: {Genre.objects.count()}')
        self.stdout.write(f'Книг: {Book.objects.count()}')
        self.stdout.write(f'Отзывов: {Review.objects.count()}')
        self.stdout.write(f'Заявок: {BookRequest.objects.count()}')
        self.stdout.write('\nЛогины / пароли:')
        self.stdout.write('  alice    / AliceBook2026!')
        self.stdout.write('  bob      / BobBook2026!')
        self.stdout.write('  charlie  / CharlieBook2026!')
        self.stdout.write('  diana    / DianaBook2026!')