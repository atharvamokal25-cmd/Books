"""DRF ModelSerializers for the Book Management System API."""

from rest_framework import serializers

from .models import Author, Book
from .validators import normalize_non_blank


class AuthorSerializer(serializers.ModelSerializer):
    """Serializer for Author CRUD operations."""

    book_count = serializers.SerializerMethodField()

    class Meta:
        model = Author
        fields = ["id", "name", "book_count"]

    def get_book_count(self, obj: Author) -> int:
        if hasattr(obj, "book_count"):
            return obj.book_count
        return obj.books.count()

    def validate_name(self, value: str) -> str:
        cleaned = normalize_non_blank(
            value,
            "Author name",
            error_cls=serializers.ValidationError,
        )
        qs = Author.objects.filter(name__iexact=cleaned)
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(
                "An author with this name already exists."
            )
        return cleaned


class BookSerializer(serializers.ModelSerializer):
    """Serializer for Book CRUD operations with human-readable author_name."""

    author_name = serializers.CharField(source="author.name", read_only=True)

    class Meta:
        model = Book
        fields = ["id", "book_name", "author", "author_name", "publisher", "year"]

    def validate_book_name(self, value: str) -> str:
        return normalize_non_blank(
            value,
            "Book name",
            error_cls=serializers.ValidationError,
        )

    def validate_publisher(self, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = " ".join(value.split())
        return cleaned or None
