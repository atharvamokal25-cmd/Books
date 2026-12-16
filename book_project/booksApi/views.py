"""DRF ViewSets, shared CBV mixins, and HTML views for booksApi."""

from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Count, Max, Min, Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView
from rest_framework import viewsets

from .forms import AuthorForm, BookForm
from .models import Author, Book
from .serializers import AuthorSerializer, BookSerializer


def _filter_books_queryset(queryset, params):
    """Apply optional search, author, year, and publisher filters to Book querysets."""
    search = params.get("search", "").strip()
    if search:
        query = (
            Q(book_name__icontains=search)
            | Q(author__name__icontains=search)
            | Q(publisher__icontains=search)
        )
        if search.isdigit():
            query |= Q(year=int(search))
        queryset = queryset.filter(query)

    author_id = params.get("author", "").strip()
    if author_id:
        if not author_id.isdigit():
            return queryset.none()
        queryset = queryset.filter(author_id=int(author_id))

    year = params.get("year", "").strip()
    if year:
        if not year.isdigit():
            return queryset.none()
        queryset = queryset.filter(year=int(year))

    publisher = params.get("publisher", "").strip()
    if publisher:
        queryset = queryset.filter(publisher__icontains=publisher)

    return queryset


# ---------------------------------------------------------------------------
# REST API ViewSets
# ---------------------------------------------------------------------------


class AuthorViewSet(viewsets.ModelViewSet):
    """REST API endpoint for managing Authors."""

    queryset = Author.objects.annotate(book_count=Count("books")).order_by("id")
    serializer_class = AuthorSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.query_params.get("search", "").strip()
        if search:
            queryset = queryset.filter(name__icontains=search)
        return queryset


class BookViewSet(viewsets.ModelViewSet):
    """REST API endpoint for managing Books."""

    queryset = Book.objects.select_related("author").order_by("id")
    serializer_class = BookSerializer

    def get_queryset(self):
        return _filter_books_queryset(super().get_queryset(), self.request.query_params)


# ---------------------------------------------------------------------------
# Shared Web UI Mixins
# ---------------------------------------------------------------------------


class FormPageMixin(SuccessMessageMixin):
    """Inject consistent page metadata into create/update form templates."""

    page_title = ""
    page_subtitle = ""
    submit_label = "Save"
    back_url_name = "book-list"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = self.page_title
        context["page_subtitle"] = self.page_subtitle
        context["submit_label"] = self.submit_label
        context["back_url_name"] = self.back_url_name
        return context


class DeleteMessageMixin:
    """Attach a flash confirmation message using the deleted object's label."""

    delete_message = ""

    def form_valid(self, form):
        object_label = str(self.object)
        response = super().form_valid(form)
        if self.delete_message:
            messages.success(
                self.request,
                self.delete_message.format(object=object_label),
            )
        return response


# ---------------------------------------------------------------------------
# Web UI Generic Class-Based Views: Books
# ---------------------------------------------------------------------------


class BookListView(ListView):
    model = Book
    template_name = "books/book_list.html"
    context_object_name = "books"

    def get_queryset(self):
        base_qs = Book.objects.select_related("author").order_by("id")
        return _filter_books_queryset(base_qs, self.request.GET)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        year_stats = Book.objects.aggregate(min_year=Min("year"), max_year=Max("year"))
        search_query = self.request.GET.get("search", "").strip()
        selected_author = self.request.GET.get("author", "").strip()
        selected_year = self.request.GET.get("year", "").strip()

        context["total_books"] = Book.objects.count()
        context["total_authors"] = Author.objects.count()
        context["total_publishers"] = (
            Book.objects.exclude(publisher__isnull=True)
            .exclude(publisher="")
            .values("publisher")
            .distinct()
            .count()
        )
        context["min_year"] = year_stats["min_year"]
        context["max_year"] = year_stats["max_year"]
        context["authors"] = Author.objects.order_by("name", "id")
        context["years"] = (
            Book.objects.filter(year__isnull=False)
            .order_by("-year")
            .values_list("year", flat=True)
            .distinct()
        )
        context["search_query"] = search_query
        context["selected_author"] = selected_author
        context["selected_year"] = selected_year
        context["has_filters"] = bool(
            search_query or selected_author or selected_year
        )
        return context


class BookCreateView(FormPageMixin, CreateView):
    model = Book
    form_class = BookForm
    template_name = "books/book_form.html"
    success_url = reverse_lazy("book-list")
    success_message = 'Book "%(book_name)s" was added.'
    page_title = "Add Book"
    page_subtitle = "Catalog a new book with its author, publisher, and year."
    submit_label = "Save Book"
    back_url_name = "book-list"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["has_authors"] = Author.objects.exists()
        return context


class BookUpdateView(FormPageMixin, UpdateView):
    model = Book
    form_class = BookForm
    template_name = "books/book_form.html"
    success_url = reverse_lazy("book-list")
    success_message = 'Book "%(book_name)s" was updated.'
    page_title = "Edit Book"
    page_subtitle = "Update book title, author, publisher, or publication year."
    submit_label = "Update Book"
    back_url_name = "book-list"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["has_authors"] = Author.objects.exists()
        return context


class BookDeleteView(DeleteMessageMixin, DeleteView):
    model = Book
    template_name = "books/book_confirm_delete.html"
    success_url = reverse_lazy("book-list")
    delete_message = 'Book "{object}" was deleted.'


# ---------------------------------------------------------------------------
# Web UI Generic Class-Based Views: Authors
# ---------------------------------------------------------------------------


class AuthorListView(ListView):
    model = Author
    template_name = "books/author_list.html"
    context_object_name = "authors"

    def get_queryset(self):
        queryset = Author.objects.annotate(book_count=Count("books")).order_by("id")
        search = self.request.GET.get("search", "").strip()
        if search:
            queryset = queryset.filter(name__icontains=search)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        search_query = self.request.GET.get("search", "").strip()
        context["total_authors"] = Author.objects.count()
        context["total_books"] = Book.objects.count()
        context["active_authors"] = (
            Author.objects.filter(books__isnull=False).distinct().count()
        )
        context["search_query"] = search_query
        context["has_filters"] = bool(search_query)
        return context


class AuthorCreateView(FormPageMixin, CreateView):
    model = Author
    form_class = AuthorForm
    template_name = "books/author_form.html"
    success_url = reverse_lazy("author-list")
    success_message = 'Author "%(name)s" was added.'
    page_title = "Add Author"
    page_subtitle = "Register an author before assigning books to them."
    submit_label = "Save Author"
    back_url_name = "author-list"


class AuthorUpdateView(FormPageMixin, UpdateView):
    model = Author
    form_class = AuthorForm
    template_name = "books/author_form.html"
    success_url = reverse_lazy("author-list")
    success_message = 'Author "%(name)s" was updated.'
    page_title = "Edit Author"
    page_subtitle = "Update the author name across the catalog."
    submit_label = "Update Author"
    back_url_name = "author-list"


class AuthorDeleteView(DeleteMessageMixin, DeleteView):
    model = Author
    template_name = "books/author_confirm_delete.html"
    success_url = reverse_lazy("author-list")
    delete_message = 'Author "{object}" was deleted.'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["book_count"] = self.object.books.count()
        return context
