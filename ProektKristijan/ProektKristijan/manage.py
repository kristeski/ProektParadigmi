#!/usr/bin/env python3
"""Django's command-line utility for administrative tasks.

This file is the entry point for managing your Django project via the
command line. It wraps the ``django.core.management`` utility and
configures the appropriate settings module.

You can run commands such as ``python manage.py runserver`` to start
the development server or ``python manage.py migrate`` to apply
database migrations. For more information see Django's documentation:
https://docs.djangoproject.com/en/stable/ref/django-admin/
"""

import os
import sys


def main() -> None:
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'math_quiz_app.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
