"""Server-rendered Web UI URL configuration mounted at /."""

from django.urls import path

from .views import (
    AuthorCreateView,
    AuthorDeleteView,
    AuthorListView,
    AuthorUpdateView,
    BookCreateView,
    BookDeleteView,
    BookListView,
    BookUpdateView,
)

urlpatterns = [
    path("", BookListView.as_view(), name="book-list"),
    path("books/create/", BookCreateView.as_view(), name="book-create"),
    path("books/<int:pk>/edit/", BookUpdateView.as_view(), name="book-update"),
    path("books/<int:pk>/delete/", BookDeleteView.as_view(), name="book-delete"),
    path("authors/", AuthorListView.as_view(), name="author-list"),
    path("authors/create/", AuthorCreateView.as_view(), name="author-create"),
    path("authors/<int:pk>/edit/", AuthorUpdateView.as_view(), name="author-update"),
    path("authors/<int:pk>/delete/", AuthorDeleteView.as_view(), name="author-delete"),
]
