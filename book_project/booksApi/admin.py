"""Django Admin configuration for booksApi."""

from django.contrib import admin
from django.db.models import Count

from .models import Author, Book


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "book_count")
    search_fields = ("name",)
    ordering = ("id",)

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return queryset.annotate(_book_count=Count("books"))

    @admin.display(description="Books", ordering="_book_count")
    def book_count(self, obj):
        return obj._book_count


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("id", "book_name", "author", "publisher", "year")
    list_filter = ("author", "year", "publisher")
    search_fields = ("book_name", "author__name", "publisher")
    list_select_related = ("author",)
    ordering = ("id",)
