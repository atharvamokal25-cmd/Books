"""Domain models for the Book Management System."""

from django.core.validators import MinValueValidator
from django.db import models

from .validators import normalize_non_blank, validate_publication_year


class Author(models.Model):
    """Represents a book author (parent entity)."""

    name = models.CharField(
        max_length=150,
        unique=True,
        verbose_name="Author Name",
    )

    class Meta:
        ordering = ["id"]

    def clean(self) -> None:
        super().clean()
        if self.name is not None:
            self.name = normalize_non_blank(self.name, "Author name")

    def __str__(self) -> str:
        return self.name


class Book(models.Model):
    """Represents a cataloged book linked to an Author."""

    book_name = models.CharField(
        max_length=200,
        verbose_name="Book Name",
    )
    author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,
        related_name="books",
        verbose_name="Author Name",
    )
    publisher = models.CharField(
        max_length=150,
        blank=True,
        null=True,
        verbose_name="Publisher",
    )
    year = models.PositiveIntegerField(
        blank=True,
        null=True,
        validators=[MinValueValidator(1000), validate_publication_year],
        verbose_name="Year",
    )

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(
                fields=["book_name", "author", "publisher", "year"],
                name="unique_book_edition",
            )
        ]

    def clean(self) -> None:
        super().clean()
        if self.book_name is not None:
            self.book_name = normalize_non_blank(self.book_name, "Book name")
        if self.publisher is not None:
            cleaned_publisher = " ".join(self.publisher.split())
            self.publisher = cleaned_publisher or None

    def __str__(self) -> str:
        if self.year is not None:
            return f"{self.book_name} ({self.year})"
        return self.book_name
