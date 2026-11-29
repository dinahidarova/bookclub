from rest_framework import serializers
from catalog.models import Book, Review, BookRequest


class BookSerializer(serializers.ModelSerializer):
    owner = serializers.StringRelatedField(read_only=True)
    genre = serializers.StringRelatedField(many=True, read_only=True)

    class Meta:
        model = Book
        fields = '__all__'


class ReviewSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    book_title = serializers.CharField(source='book.title', read_only=True)

    class Meta:
        model = Review
        fields = ['id', 'user', 'book', 'book_title', 'rating', 'comment', 'is_approved', 'created_at']


class RequestSerializer(serializers.ModelSerializer):
    requester = serializers.StringRelatedField(read_only=True)
    book_title = serializers.CharField(source='book.title', read_only=True)

    class Meta:
        model = BookRequest
        fields = ['id', 'requester', 'book', 'book_title', 'status', 'message', 'requested_at']