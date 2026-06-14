# EMS Project

A simple Django-based Employee Management System (EMS) for managing employees, departments, roles, attendance, requests, and basic reports.

## Features

- User registration and login
- Employee management (add, edit, view, delete)
- Department and role management
- Attendance tracking
- Employee request handling
- Dashboard and reports overview

## Tech Stack

- Python
- Django
- SQLite

## Requirements

- Python 3.8+
- Django 5.x

## Installation

1. Clone the project
2. Navigate to the project folder
3. Create and activate a virtual environment
4. Install Django

```bash
pip install django
```

## Database Setup

Run the following commands:

```bash
python manage.py migrate
```

## Create Superuser

```bash
python manage.py createsuperuser
```

## Run the Project

```bash
python manage.py runserver
```

Then open your browser and visit:

```text
http://127.0.0.1:8000/
```

## Project Structure

- `emp_app/` - Main application logic, models, views, templates, and URLs
- `ems/` - Project settings and root URL configuration
- `db.sqlite3` - SQLite database file

## Notes

This project is intended as a basic EMS demo and can be extended with more advanced features such as export reports, email notifications, and role-based access control.
