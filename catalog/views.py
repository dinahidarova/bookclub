from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import login
from django.db.models import Avg, Q
from .models import Book, Genre, BookRequest, Review
from .forms import ReviewForm, RegisterForm, BookForm, BookRequestForm
import json
import urllib.request
import urllib.parse


def search_openlibrary(request):
    """Поиск книг во внешнем API Open Library."""
    query = request.GET.get('q', '').strip()
    results = []
    if query:
        url = 'https://openlibrary.org/search.json?' + urllib.parse.urlencode({
            'q': query,
            'limit': 10,
            'fields': 'key,title,author_name,first_publish_year,cover_i,subject',
        })
        req = urllib.request.Request(url, headers={
            'User-Agent': 'BookClubSemesterProject/1.0 (student@example.com)'
        })
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                results = data.get('docs', [])
        except Exception:
            messages.error(request, 'Не удалось связаться с Open Library. Попробуйте позже.')
    return render(request, 'bookclub/openlibrary_search.html', {
        'query': query,
        'results': results,
    })


def import_from_openlibrary(request):
    """Заполняет форму add_book данными из Open Library (через GET-параметры)."""
    title = request.GET.get('title', '')
    author = request.GET.get('author', '')
    year = request.GET.get('year', '')
    cover_id = request.GET.get('cover', '')
    subjects = request.GET.get('subjects', '')

    # Формируем описание из subjects + год
    description_parts = []
    if subjects:
        description_parts.append(f"Темы: {subjects}")
    if year:
        description_parts.append(f"Впервые опубликовано: {year}")
    description = '\n'.join(description_parts) or 'Описание не найдено — дополните вручную.'

    # Находим или создаём жанры из subjects (первые 3)
    genre_names = [s.strip() for s in subjects.split(',')[:3] if s.strip()]
    genres = []
    for gname in genre_names:
        g, _ = Genre.objects.get_or_create(name=gname[:50])  # ограничение max_length=50
        genres.append(g.pk)

    # Сохраняем во временный черновик формы через session
    request.session['ol_draft'] = {
        'title': title,
        'author': author,
        'description': description,
        'genres': genres,
        'cover_id': cover_id,
    }
    return redirect('add_book_from_draft')

@login_required
def add_book_from_draft(request):
    """Форма добавления книги, предзаполненная из Open Library."""
    draft = request.session.pop('ol_draft', {})
    initial = {
        'title': draft.get('title', ''),
        'author': draft.get('author', ''),
        'description': draft.get('description', ''),
    }

    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            book = form.save(commit=False)
            book.owner = request.user
            book.save()
            form.save_m2m()
            messages.success(request, f"Книга «{book.title}» добавлена!")
            return redirect('book_detail', pk=book.pk)
    else:
        form = BookForm(initial=initial)
        if draft.get('genres'):
            form.fields['genre'].initial = draft['genres']

    return render(request, 'bookclub/book_form.html', {
        'form': form,
        'title': 'Добавить книгу (из Open Library)',
        'ol_cover_id': draft.get('cover_id'),
    })


# ========== ГЛАВНАЯ И КАТАЛОГ ==========

def home(request):
    books = Book.objects.filter(available=True)[:8]
    stats = {
        'books': Book.objects.filter(available=True).count(),
        'users': Book.objects.values('owner').distinct().count(),
        'reviews': Review.objects.filter(is_approved=True).count(),
    }
    return render(request, 'bookclub/home.html', {'books': books, 'stats': stats})


def book_list(request):
    books = Book.objects.filter(available=True)
    genre_id = request.GET.get('genre')
    search = request.GET.get('search')
    if genre_id:
        books = books.filter(genre__id=genre_id).distinct()
    if search:
        books = books.filter(
            Q(title__icontains=search) | Q(author__icontains=search)
        )
    genres = Genre.objects.all()
    return render(request, 'bookclub/book_list.html', {
        'books': books, 'genres': genres,
        'selected_genre': genre_id, 'search': search or ''
    })


def about(request):
    return render(request, 'bookclub/about.html')


# ========== СТРАНИЦА КНИГИ ==========

def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    reviews = book.reviews.filter(is_approved=True).select_related('user')
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg'] or 0
    user_review = None
    if request.user.is_authenticated:
        user_review = reviews.filter(user=request.user).first()

    form = None
    if request.user.is_authenticated and not user_review:
        form = ReviewForm()

    # Может ли текущий пользователь просить книгу?
    can_request = (
        request.user.is_authenticated
        and request.user != book.owner
        and book.available
        and not BookRequest.objects.filter(
            requester=request.user, book=book, status__in=['pending', 'approved']
        ).exists()
    )
    request_form = BookRequestForm() if can_request else None

    return render(request, 'bookclub/book_detail.html', {
        'book': book,
        'reviews': reviews,
        'avg_rating': round(avg_rating, 1),
        'form': form,
        'user_review': user_review,
        'can_request': can_request,
        'request_form': request_form,
    })


# ========== КНИГИ ПОЛЬЗОВАТЕЛЯ ==========

@login_required
def add_book(request):
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            book = form.save(commit=False)
            book.owner = request.user
            book.save()
            form.save_m2m()
            messages.success(request, f"Книга «{book.title}» добавлена в каталог!")
            return redirect('book_detail', pk=book.pk)
    else:
        form = BookForm()
    return render(request, 'bookclub/book_form.html', {'form': form, 'title': 'Добавить книгу'})


@login_required
def edit_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.owner != request.user:
        messages.error(request, "Вы можете редактировать только свои книги.")
        return redirect('book_detail', pk=pk)
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, "Книга обновлена.")
            return redirect('book_detail', pk=book.pk)
    else:
        form = BookForm(instance=book)
    return render(request, 'bookclub/book_form.html', {'form': form, 'title': 'Редактировать книгу'})


@login_required
def delete_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.owner != request.user:
        messages.error(request, "Вы можете удалять только свои книги.")
        return redirect('book_detail', pk=pk)
    if request.method == 'POST':
        book.delete()
        messages.success(request, "Книга удалена.")
        return redirect('profile')
    return render(request, 'bookclub/book_confirm_delete.html', {'book': book})


# ========== ЗАЯВКИ ==========

@login_required
def request_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.owner == request.user:
        messages.warning(request, "Нельзя запросить собственную книгу.")
        return redirect('book_detail', pk=pk)
    if not book.available:
        messages.warning(request, "Книга сейчас недоступна.")
        return redirect('book_detail', pk=pk)
    if BookRequest.objects.filter(requester=request.user, book=book, status__in=['pending', 'approved']).exists():
        messages.warning(request, "У вас уже есть активная заявка на эту книгу.")
        return redirect('book_detail', pk=pk)

    if request.method == 'POST':
        form = BookRequestForm(request.POST)
        if form.is_valid():
            req = form.save(commit=False)
            req.requester = request.user
            req.book = book
            req.save()
            messages.success(request, f"Заявка на «{book.title}» отправлена владельцу.")
            return redirect('my_requests')
    else:
        form = BookRequestForm()
    return render(request, 'bookclub/request_form.html', {'form': form, 'book': book})


@login_required
def my_requests(request):
    all_outgoing = BookRequest.objects.filter(requester=request.user).select_related('book', 'book__owner')
    active = all_outgoing.filter(status__in=['pending', 'approved'])
    returned = all_outgoing.filter(status='returned')
    rejected = all_outgoing.filter(status='rejected')
    return render(request, 'bookclub/my_requests.html', {
        'active': active,
        'returned': returned,
        'rejected': rejected,
    })

@login_required
def incoming_requests(request):
    """Заявки на мои книги (кто-то хочет взять у меня)."""
    incoming = BookRequest.objects.filter(book__owner=request.user).select_related('book', 'requester')
    return render(request, 'bookclub/incoming_requests.html', {'incoming': incoming})


@login_required
def respond_request(request, pk, action):
    """Одобрить/отклонить/отметить возврат. Доступно только владельцу книги."""
    req = get_object_or_404(BookRequest, pk=pk)
    if req.book.owner != request.user:
        messages.error(request, "Это не ваша заявка.")
        return redirect('incoming_requests')

    from django.utils import timezone
    if action == 'approve':
        req.status = 'approved'
        req.approved_at = timezone.now()
        req.book.available = False
        req.book.save()
        messages.success(request, "Заявка одобрена. Книга теперь недоступна до возврата.")
    elif action == 'reject':
        req.status = 'rejected'
        messages.info(request, "Заявка отклонена.")
    elif action == 'return':
        req.status = 'returned'
        req.returned_at = timezone.now()
        req.book.available = True
        req.book.save()
        messages.success(request, "Книга возвращена, снова доступна.")
    req.save()
    return redirect('incoming_requests')


# ========== ОТЗЫВЫ ==========

@login_required
def add_review(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if Review.objects.filter(user=request.user, book=book).exists():
        messages.warning(request, "Вы уже оставили отзыв на эту книгу.")
        return redirect('book_detail', pk=pk)
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.book = book
            review.save()
            messages.success(request, "Спасибо за отзыв!")
    return redirect('book_detail', pk=pk)


# ========== ЛИЧНЫЙ КАБИНЕТ ==========

@login_required
def profile(request):
    my_books = Book.objects.filter(owner=request.user).order_by('-created_at')
    my_reviews = Review.objects.filter(user=request.user).select_related('book')
    outgoing = BookRequest.objects.filter(requester=request.user).select_related('book')
    incoming_count = BookRequest.objects.filter(book__owner=request.user, status='pending').count()
    return render(request, 'bookclub/profile.html', {
        'my_books': my_books,
        'my_reviews': my_reviews,
        'outgoing': outgoing,
        'incoming_count': incoming_count,
    })


# ========== РЕГИСТРАЦИЯ ==========

def register(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Добро пожаловать, {user.username}!")
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'auth/register.html', {'form': form})

def user_profile(request, username):
    from django.contrib.auth.models import User
    from django.shortcuts import get_object_or_404 as _g
    owner = _g(User, username=username)
    books = Book.objects.filter(owner=owner, available=True).order_by('-created_at')
    reviews = Review.objects.filter(user=owner, is_approved=True).select_related('book').order_by('-created_at')[:10]
    return render(request, 'bookclub/user_profile.html', {
        'owner': owner,
        'books': books,
        'reviews': reviews,
    })