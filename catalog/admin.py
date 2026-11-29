from django.contrib import admin
from django.utils import timezone
from .models import Genre, Book, BookRequest, Review


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ('name',)


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'owner', 'condition', 'available', 'created_at')
    list_filter = ('available', 'condition', 'genre')
    search_fields = ('title', 'author', 'owner__username')


@admin.register(BookRequest)
class BookRequestAdmin(admin.ModelAdmin):
    list_display = ('requester', 'book', 'status', 'requested_at')
    list_filter = ('status',)
    search_fields = ('requester__username', 'book__title')
    actions = ['approve_requests', 'reject_requests', 'mark_returned']

    @admin.action(description="✅ Одобрить выбранные заявки")
    def approve_requests(self, request, queryset):
        updated = queryset.update(status='approved', approved_at=timezone.now())
        self.message_user(request, f"Одобрено: {updated}")

    @admin.action(description="❌ Отклонить выбранные заявки")
    def reject_requests(self, request, queryset):
        updated = queryset.update(status='rejected')
        self.message_user(request, f"Отклонено: {updated}")

    @admin.action(description="📚 Отметить как возвращённые")
    def mark_returned(self, request, queryset):
        updated = queryset.update(status='returned', returned_at=timezone.now())
        self.message_user(request, f"Возвращено: {updated}")


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'book', 'rating', 'is_approved', 'created_at')
    list_filter = ('is_approved', 'rating')
    search_fields = ('user__username', 'book__title', 'comment')
    actions = ['approve_reviews', 'reject_reviews']

    @admin.action(description="✅ Одобрить выбранные отзывы")
    def approve_reviews(self, request, queryset):
        updated = queryset.update(is_approved=True)
        self.message_user(request, f"Одобрено: {updated}")

    @admin.action(description="❌ Снять с публикации")
    def reject_reviews(self, request, queryset):
        updated = queryset.update(is_approved=False)
        self.message_user(request, f"Снято: {updated}")