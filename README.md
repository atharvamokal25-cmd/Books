# Book Management System

A Django + Django REST Framework + Server-Rendered Web UI application for managing books and authors by **Book Name**, **Author Name**, **Publisher**, and **Year**.

## Tech Stack

- Python 3.13
- Django 6.1.4
- Django REST Framework 3.18.3
- MySQL (`mysqlclient` / `PyMySQL`)
- HTML5 + CSS3

## Project Structure

```text
Book Management System/
├── .gitignore
├── README.md
└── book_project/
    ├── manage.py
    ├── requirements.txt
    ├── book_project/
    │   ├── settings.py
    │   ├── urls.py
    │   ├── asgi.py
    │   └── wsgi.py
    └── booksApi/
        ├── migrations/
        ├── static/books/css/styles.css
        ├── templates/books/
        ├── admin.py
        ├── apps.py
        ├── forms.py
        ├── models.py
        ├── serializers.py
        ├── tests.py
        ├── urls.py
        ├── validators.py
        ├── views.py
        └── web_urls.py
```

## Setup & Run

1. **Create and activate a virtual environment**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
2. **Install dependencies**
   ```powershell
   pip install -r book_project\requirements.txt
   ```
3. **Create the MySQL database (`booksmdb` on port `3307`)**
   ```sql
   CREATE DATABASE IF NOT EXISTS booksmdb CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
   ```
4. **Set your MySQL password and run migrations**
   ```powershell
   cd book_project
   $env:DB_PASSWORD = "your_mysql_password"
   python manage.py migrate
   ```
5. **Run tests and start the development server**
   ```powershell
   python manage.py test -v 2
   python manage.py runserver
   ```
6. **Endpoints**
   - Web UI (Books): `http://127.0.0.1:8000/`
   - Web UI (Authors): `http://127.0.0.1:8000/authors/`
   - REST API: `http://127.0.0.1:8000/api/`
   - Admin: `http://127.0.0.1:8000/admin/`
