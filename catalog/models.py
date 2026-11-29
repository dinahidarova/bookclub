from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse


class Genre(models.Model):
    name = models.CharField(max_length=50, verbose_name="Жанр")

    class Meta:
        verbose_name = "Жанр"
        verbose_name_plural = "Жанры"

    def __str__(self):
        return self.name


class Book(models.Model):
    # Владелец — пользователь, который выставляет книгу
    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='books',
        verbose_name="Владелец"
    )
    title = models.CharField(max_length=200, verbose_name="Название")
    author = models.CharField(max_length=150, verbose_name="Автор")
    genre = models.ManyToManyField(Genre, blank=True, verbose_name="Жанры")
    description = models.TextField(verbose_name="Описание")
    condition = models.CharField(
        max_length=20,
        choices=[
            ('new', 'Как новая'),
            ('good', 'Хорошее'),
            ('used', 'Б/у'),
        ],
        default='good',
        verbose_name="Состояние"
    )
    image = models.ImageField(upload_to='books/', blank=True, null=True, verbose_name="Обложка")
    available = models.BooleanField(default=True, verbose_name="Доступна для обмена")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Добавлена")

    class Meta:
        verbose_name = "Книга"
        verbose_name_plural = "Книги"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.author})"

    def get_absolute_url(self):
        return reverse('book_detail', args=[str(self.pk)])


class BookRequest(models.Model):
    """Заявка на одалживание книги — от пользователя владельцу книги."""
    STATUS_CHOICES = [
        ('pending', 'Ожидает'),
        ('approved', 'Одобрена'),
        ('rejected', 'Отклонена'),
        ('returned', 'Возвращена'),
    ]
    requester = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='outgoing_requests',
        verbose_name="Кто просит"
    )
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='requests', verbose_name="Книга")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="Статус")
    message = models.TextField(blank=True, verbose_name="Сообщение владельцу")
    requested_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата заявки")
    approved_at = models.DateTimeField(null=True, blank=True, verbose_name="Дата одобрения")
    returned_at = models.DateTimeField(null=True, blank=True, verbose_name="Дата возврата")

    class Meta:
        verbose_name = "Заявка"
        verbose_name_plural = "Заявки"
        ordering = ['-requested_at']

    def __str__(self):
        return f"{self.requester.username} → {self.book.title} ({self.get_status_display()})"


class Review(models.Model):
    """Обсуждение книги — отзыв с оценкой."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='reviews', verbose_name="Книга")
    rating = models.PositiveIntegerField(verbose_name="Оценка (1-5)")
    comment = models.TextField(blank=True, verbose_name="Комментарий")
    is_approved = models.BooleanField(default=True, verbose_name="Одобрен")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата")

    class Meta:
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"
        unique_together = ('user', 'book')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} — {self.book.title} ({self.rating}★)"