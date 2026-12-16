"""
URL configuration for book_project project.
"""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("booksApi.urls")),
    path("", include("booksApi.web_urls")),
]
