from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),

    path('books/search-openlibrary/', views.search_openlibrary, name='search_openlibrary'),
    path('books/import-openlibrary/', views.import_from_openlibrary, name='import_openlibrary'),
    path('books/add-from-draft/', views.add_book_from_draft, name='add_book_from_draft'),

    # Книги
    path('books/', views.book_list, name='book_list'),
    path('books/<int:pk>/', views.book_detail, name='book_detail'),
    path('books/add/', views.add_book, name='add_book'),
    path('books/<int:pk>/edit/', views.edit_book, name='edit_book'),
    path('books/<int:pk>/delete/', views.delete_book, name='delete_book'),

    # Заявки
    path('books/<int:pk>/request/', views.request_book, name='request_book'),
    path('my-requests/', views.my_requests, name='my_requests'),
    path('incoming-requests/', views.incoming_requests, name='incoming_requests'),
    path('requests/<int:pk>/<str:action>/', views.respond_request, name='respond_request'),

    # Отзывы
    path('books/<int:pk>/review/', views.add_review, name='add_review'),

    # Пользователи
    path('users/<str:username>/', views.user_profile, name='user_profile'),
    path('profile/', views.profile, name='profile'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='auth/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
]