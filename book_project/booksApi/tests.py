"""Three-tier test suite: ModelTests, ApiTests, and WebViewTests."""

from datetime import date

from django.contrib import admin
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Author, Book


class ModelTests(TestCase):
    """Domain model integrity, validators, string formatting, and cascades."""

    def test_str_formatting(self):
        author = Author.objects.create(name="Robert C. Martin")
        book = Book.objects.create(
            book_name="Clean Code",
            author=author,
            publisher="Prentice Hall",
            year=2008,
        )
        self.assertEqual(str(author), "Robert C. Martin")
        self.assertEqual(str(book), "Clean Code (2008)")

    def test_cascade_delete_from_author_to_books(self):
        author = Author.objects.create(name="Martin Fowler")
        Book.objects.create(
            book_name="Refactoring",
            author=author,
            publisher="Addison-Wesley",
            year=2018,
        )
        Book.objects.create(
            book_name="Patterns of Enterprise Application Architecture",
            author=author,
            publisher="Addison-Wesley",
            year=2002,
        )
        self.assertEqual(Book.objects.count(), 2)
        author.delete()
        self.assertEqual(Author.objects.count(), 0)
        self.assertEqual(Book.objects.count(), 0)

    def test_uniqueness_constraints_raise_integrity_error(self):
        author = Author.objects.create(name="Eric Evans")
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Author.objects.create(name="Eric Evans")

        Book.objects.create(
            book_name="Domain-Driven Design",
            author=author,
            publisher="Addison-Wesley",
            year=2003,
        )
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Book.objects.create(
                    book_name="Domain-Driven Design",
                    author=author,
                    publisher="Addison-Wesley",
                    year=2003,
                )

    def test_full_clean_validators(self):
        author = Author.objects.create(name="Donald Knuth")

        blank_author = Author(name="   ")
        with self.assertRaises(ValidationError):
            blank_author.full_clean()

        early_year_book = Book(
            book_name="The Art of Computer Programming",
            author=author,
            publisher="Addison-Wesley",
            year=999,
        )
        with self.assertRaises(ValidationError):
            early_year_book.full_clean()

        future_year_book = Book(
            book_name="Future Book",
            author=author,
            publisher="Addison-Wesley",
            year=date.today().year + 2,
        )
        with self.assertRaises(ValidationError):
            future_year_book.full_clean()

        blank_book_name = Book(
            book_name="   ",
            author=author,
            publisher="Addison-Wesley",
            year=2020,
        )
        with self.assertRaises(ValidationError):
            blank_book_name.full_clean()

        optional_fields_book = Book(
            book_name="Optional Fields Book",
            author=author,
            publisher=None,
            year=None,
        )
        optional_fields_book.full_clean()
        self.assertEqual(str(optional_fields_book), "Optional Fields Book")

    def test_models_registered_in_admin(self):
        self.assertIn(Author, admin.site._registry)
        self.assertIn(Book, admin.site._registry)


class ApiTests(APITestCase):
    """REST API endpoints (/api/), CRUD lifecycle, filters, and validation."""

    def test_api_root_discovery(self):
        response = self.client.get("/api/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("authors", response.data)
        self.assertIn("books", response.data)
        self.assertTrue(response.data["authors"].endswith("/api/authors/"))
        self.assertTrue(response.data["books"].endswith("/api/books/"))

    def test_author_crud_lifecycle(self):
        create_resp = self.client.post(
            "/api/authors/",
            {"name": "  Andrew   Hunt  "},
            format="json",
        )
        self.assertEqual(create_resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(create_resp.data["name"], "Andrew Hunt")
        self.assertEqual(create_resp.data["book_count"], 0)
        author_id = create_resp.data["id"]

        list_resp = self.client.get("/api/authors/")
        self.assertEqual(list_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(list_resp.data), 1)

        patch_resp = self.client.patch(
            f"/api/authors/{author_id}/",
            {"name": "Andy Hunt"},
            format="json",
        )
        self.assertEqual(patch_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_resp.data["name"], "Andy Hunt")

        delete_resp = self.client.delete(f"/api/authors/{author_id}/")
        self.assertEqual(delete_resp.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Author.objects.count(), 0)

    def test_book_crud_lifecycle(self):
        author = Author.objects.create(name="Joshua Bloch")

        create_resp = self.client.post(
            "/api/books/",
            {
                "book_name": "  Effective   Java  ",
                "author": author.id,
                "publisher": "  Addison-Wesley  ",
                "year": 2018,
            },
            format="json",
        )
        self.assertEqual(create_resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(create_resp.data["book_name"], "Effective Java")
        self.assertEqual(create_resp.data["author_name"], "Joshua Bloch")
        self.assertEqual(create_resp.data["publisher"], "Addison-Wesley")
        self.assertEqual(create_resp.data["year"], 2018)
        book_id = create_resp.data["id"]

        detail_resp = self.client.get(f"/api/books/{book_id}/")
        self.assertEqual(detail_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(detail_resp.data["author_name"], "Joshua Bloch")

        patch_resp = self.client.patch(
            f"/api/books/{book_id}/",
            {"year": 2019, "publisher": "Pearson"},
            format="json",
        )
        self.assertEqual(patch_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_resp.data["year"], 2019)
        self.assertEqual(patch_resp.data["publisher"], "Pearson")

        delete_resp = self.client.delete(f"/api/books/{book_id}/")
        self.assertEqual(delete_resp.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Book.objects.count(), 0)

    def test_api_filtering(self):
        martin = Author.objects.create(name="Robert C. Martin")
        evans = Author.objects.create(name="Eric Evans")
        Book.objects.create(
            book_name="Clean Code",
            author=martin,
            publisher="Prentice Hall",
            year=2008,
        )
        Book.objects.create(
            book_name="Domain-Driven Design",
            author=evans,
            publisher="Addison-Wesley",
            year=2003,
        )

        by_search_title = self.client.get("/api/books/?search=Clean")
        self.assertEqual(len(by_search_title.data), 1)
        self.assertEqual(by_search_title.data[0]["book_name"], "Clean Code")

        by_search_year = self.client.get("/api/books/?search=2003")
        self.assertEqual(len(by_search_year.data), 1)
        self.assertEqual(by_search_year.data[0]["author_name"], "Eric Evans")

        by_author = self.client.get(f"/api/books/?author={martin.id}")
        self.assertEqual(len(by_author.data), 1)
        self.assertEqual(by_author.data[0]["book_name"], "Clean Code")

        by_year = self.client.get("/api/books/?year=2003")
        self.assertEqual(len(by_year.data), 1)

        by_publisher = self.client.get("/api/books/?publisher=Prentice")
        self.assertEqual(len(by_publisher.data), 1)

        invalid_author_filter = self.client.get("/api/books/?author=notanumber")
        self.assertEqual(invalid_author_filter.status_code, status.HTTP_200_OK)
        self.assertEqual(len(invalid_author_filter.data), 0)

        author_search = self.client.get("/api/authors/?search=Evans")
        self.assertEqual(len(author_search.data), 1)
        self.assertEqual(author_search.data[0]["book_count"], 1)

    def test_api_validation_rejections(self):
        author = Author.objects.create(name="Kent Beck")

        dup_author = self.client.post(
            "/api/authors/",
            {"name": "kent beck"},
            format="json",
        )
        self.assertEqual(dup_author.status_code, status.HTTP_400_BAD_REQUEST)

        bad_year = self.client.post(
            "/api/books/",
            {
                "book_name": "Test-Driven Development",
                "author": author.id,
                "publisher": "Addison-Wesley",
                "year": 950,
            },
            format="json",
        )
        self.assertEqual(bad_year.status_code, status.HTTP_400_BAD_REQUEST)

        blank_book = self.client.post(
            "/api/books/",
            {
                "book_name": "   ",
                "author": author.id,
                "publisher": "Addison-Wesley",
                "year": 2002,
            },
            format="json",
        )
        self.assertEqual(blank_book.status_code, status.HTTP_400_BAD_REQUEST)

        self.client.post(
            "/api/books/",
            {
                "book_name": "Test-Driven Development",
                "author": author.id,
                "publisher": "Addison-Wesley",
                "year": 2002,
            },
            format="json",
        )
        dup_book = self.client.post(
            "/api/books/",
            {
                "book_name": "Test-Driven Development",
                "author": author.id,
                "publisher": "Addison-Wesley",
                "year": 2002,
            },
            format="json",
        )
        self.assertEqual(dup_book.status_code, status.HTTP_400_BAD_REQUEST)


class WebViewTests(TestCase):
    """Server-rendered HTML views, empty states, forms, filters, and deletes."""

    def test_empty_state_and_prerequisite_warnings(self):
        list_resp = self.client.get(reverse("book-list"))
        self.assertEqual(list_resp.status_code, 200)
        self.assertContains(list_resp, "Add an author before cataloging books")
        self.assertNotContains(list_resp, 'href="/api/"')
        self.assertNotContains(list_resp, "REST API")

        form_resp = self.client.get(reverse("book-create"))
        self.assertEqual(form_resp.status_code, 200)
        self.assertContains(form_resp, "Create an author first")

        Author.objects.create(name="Grady Booch")
        ready_list_resp = self.client.get(reverse("book-list"))
        self.assertContains(ready_list_resp, "No books cataloged yet")

    def test_author_web_crud_and_cascade_warning(self):
        create_resp = self.client.post(
            reverse("author-create"),
            {"name": "  Neal   Ford  "},
            follow=True,
        )
        self.assertEqual(create_resp.status_code, 200)
        self.assertContains(create_resp, "Author &quot;Neal Ford&quot; was added.")
        author = Author.objects.get(name="Neal Ford")

        search_author = self.client.get(reverse("author-list"), {"search": "Neal"})
        self.assertContains(search_author, "Neal Ford")
        self.assertContains(search_author, 'class="nav-link active"')

        dup_resp = self.client.post(
            reverse("author-create"),
            {"name": "neal ford"},
        )
        self.assertEqual(dup_resp.status_code, 200)
        self.assertContains(dup_resp, "An author with this name already exists.")

        update_resp = self.client.post(
            reverse("author-update", args=[author.pk]),
            {"name": "Neal Ford Jr."},
            follow=True,
        )
        self.assertEqual(update_resp.status_code, 200)
        self.assertContains(update_resp, "Neal Ford Jr.")

        Book.objects.create(
            book_name="Building Evolutionary Architectures",
            author=author,
            publisher="O'Reilly Media",
            year=2017,
        )
        confirm_resp = self.client.get(reverse("author-delete", args=[author.pk]))
        self.assertEqual(confirm_resp.status_code, 200)
        self.assertContains(confirm_resp, "Cascade Warning:")
        self.assertContains(confirm_resp, "1</strong> associated book.")

        delete_resp = self.client.post(
            reverse("author-delete", args=[author.pk]),
            follow=True,
        )
        self.assertEqual(delete_resp.status_code, 200)
        self.assertEqual(Author.objects.count(), 0)
        self.assertEqual(Book.objects.count(), 0)

    def test_book_web_crud_search_and_validation(self):
        author = Author.objects.create(name="Gene Kim")

        invalid_resp = self.client.post(
            reverse("book-create"),
            {
                "book_name": "The Phoenix Project",
                "author": author.pk,
                "publisher": "IT Revolution",
                "year": 500,
            },
        )
        self.assertEqual(invalid_resp.status_code, 200)
        self.assertContains(invalid_resp, "Ensure this value is greater than or equal to 1000.")

        create_resp = self.client.post(
            reverse("book-create"),
            {
                "book_name": "The Phoenix Project",
                "author": author.pk,
                "publisher": "IT Revolution",
                "year": 2013,
            },
            follow=True,
        )
        self.assertEqual(create_resp.status_code, 200)
        self.assertContains(create_resp, "Book &quot;The Phoenix Project&quot; was added.")
        book = Book.objects.get()

        dup_book_resp = self.client.post(
            reverse("book-create"),
            {
                "book_name": "The Phoenix Project",
                "author": author.pk,
                "publisher": "IT Revolution",
                "year": 2013,
            },
        )
        self.assertEqual(dup_book_resp.status_code, 200)
        self.assertContains(dup_book_resp, "already exists")

        by_author = self.client.get(reverse("book-list"), {"author": author.pk})
        self.assertContains(by_author, "The Phoenix Project")

        by_year = self.client.get(reverse("book-list"), {"year": "2013"})
        self.assertContains(by_year, "The Phoenix Project")

        search_match = self.client.get(reverse("book-list"), {"search": "Revolution"})
        self.assertContains(search_match, "The Phoenix Project")

        search_miss = self.client.get(reverse("book-list"), {"search": "Nonexistent"})
        self.assertContains(search_miss, "No matching books found")
        self.assertContains(search_miss, "Clear Filters")

        update_resp = self.client.post(
            reverse("book-update", args=[book.pk]),
            {
                "book_name": "The Unicorn Project",
                "author": author.pk,
                "publisher": "IT Revolution",
                "year": 2019,
            },
            follow=True,
        )
        self.assertEqual(update_resp.status_code, 200)
        self.assertContains(update_resp, "The Unicorn Project")
        self.assertContains(update_resp, "2019")

        delete_confirm = self.client.get(reverse("book-delete", args=[book.pk]))
        self.assertContains(delete_confirm, "The Unicorn Project")

        delete_resp = self.client.post(
            reverse("book-delete", args=[book.pk]),
            follow=True,
        )
        self.assertEqual(delete_resp.status_code, 200)
        self.assertEqual(Book.objects.count(), 0)
        self.assertContains(delete_resp, "Book &quot;The Unicorn Project (2019)&quot; was deleted.")
