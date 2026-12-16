"""Shared validation and normalization helpers for booksApi."""

from datetime import date

from django.core.exceptions import ValidationError


def max_publication_year() -> int:
    """Return the upper bound allowed for publication years."""
    return date.today().year + 1


def validate_publication_year(value: int) -> None:
    """Validate that a publication year is not unreasonably far in the future."""
    upper_bound = max_publication_year()
    if value > upper_bound:
        raise ValidationError(
            f"Publication year cannot be greater than {upper_bound}."
        )


def normalize_non_blank(
    value: str,
    field_label: str,
    error_cls: type[Exception] = ValidationError,
) -> str:
    """Normalize internal whitespace and reject blank or whitespace-only text."""
    cleaned = " ".join((value or "").split())
    if not cleaned:
        raise error_cls(f"{field_label} cannot be blank.")
    return cleaned
