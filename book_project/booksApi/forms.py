"""Django ModelForms for the Book Management System Web UI."""

from django import forms
from django.core.exceptions import ValidationError

from .models import Author, Book
from .validators import max_publication_year, normalize_non_blank


class AuthorForm(forms.ModelForm):
    """Form for creating and editing Author records."""

    class Meta:
        model = Author
        fields = ["name"]
        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "e.g., Robert C. Martin",
                    "autofocus": True,
                }
            ),
        }

    def clean_name(self) -> str:
        cleaned = normalize_non_blank(
            self.cleaned_data.get("name", ""),
            "Author name",
        )
        qs = Author.objects.filter(name__iexact=cleaned)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise ValidationError("An author with this name already exists.")
        return cleaned


class BookForm(forms.ModelForm):
    """Form for creating and editing Book records."""

    class Meta:
        model = Book
        fields = ["book_name", "author", "publisher", "year"]
        widgets = {
            "book_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "e.g., Clean Code",
                    "autofocus": True,
                }
            ),
            "author": forms.Select(attrs={"class": "form-control"}),
            "publisher": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "e.g., Prentice Hall",
                }
            ),
            "year": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "e.g., 2008",
                    "min": 1000,
                    "max": max_publication_year(),
                }
            ),
        }

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.fields["author"].queryset = Author.objects.order_by("name", "id")
        self.fields["author"].empty_label = "Select an author"

    def clean_book_name(self) -> str:
        return normalize_non_blank(
            self.cleaned_data.get("book_name", ""),
            "Book name",
        )

    def clean_publisher(self) -> str | None:
        cleaned = " ".join((self.cleaned_data.get("publisher") or "").split())
        return cleaned or None
