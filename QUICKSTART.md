# 🚀 Quick Start Guide

## First Time Setup (Run Once)

```bash
# 1. Create database tables
uv run python manage.py makemigrations
uv run python manage.py migrate

# 2. Create admin user (optional but recommended)
uv run python manage.py createsuperuser
# Enter: username, email (optional), password

# 3. Start the server
uv run python manage.py runserver
```

**Then visit:** http://127.0.0.1:8000/

---

## Daily Usage

### Start the Development Server
```bash
uv run python manage.py runserver
```

### Stop the Server
Press `Ctrl + C` in the terminal

---

## Common Commands

### Database Management
```bash
# Create new migrations (after model changes)
uv run python manage.py makemigrations

# Apply migrations
uv run python manage.py migrate

# Reset database (WARNING: Deletes all data!)
rm db.sqlite3
uv run python manage.py migrate
```

### Admin User Management
```bash
# Create superuser
uv run python manage.py createsuperuser

# Change password for a user
uv run python manage.py changepassword <username>
```

### Django Shell (Interactive Python)
```bash
# Open Django shell
uv run python manage.py shell

# Example commands in shell:
>>> from todos.models import Todo
>>> Todo.objects.all()  # View all TODOs
>>> Todo.objects.filter(is_completed=True)  # View completed
>>> todo = Todo.objects.create(title="Test", priority="HIGH")
>>> todo.save()
```

### Testing
```bash
# Run all tests
uv run python manage.py test

# Run tests for todos app only
uv run python manage.py test todos

# Run with verbose output
uv run python manage.py test --verbosity=2
```

---

## URLs to Remember

| URL | Purpose |
|-----|---------|
| http://127.0.0.1:8000/ | Main TODO List |
| http://127.0.0.1:8000/create/ | Create New TODO |
| http://127.0.0.1:8000/admin/ | Admin Panel |

---

## Troubleshooting

### Port Already in Use
```bash
# Use a different port
uv run python manage.py runserver 8001
```

### Database Locked Error
```bash
# Stop all running servers, then restart
uv run python manage.py runserver
```

### Migrations Out of Sync
```bash
# Show current migration status
uv run python manage.py showmigrations

# Apply specific migration
uv run python manage.py migrate todos <migration_name>
```

### Static Files Not Loading
```bash
# Collect static files
uv run python manage.py collectstatic --noinput
```

### Clear All TODOs (Keep Database Structure)
```bash
uv run python manage.py shell
>>> from todos.models import Todo
>>> Todo.objects.all().delete()
>>> exit()
```

---

## Development Workflow

### Adding New Fields to Model

1. Edit `todos/models.py`
2. Create migrations: `uv run python manage.py makemigrations`
3. Review migration file in `todos/migrations/`
4. Apply migration: `uv run python manage.py migrate`
5. Update forms, views, and templates as needed

### Adding New Views

1. Add view function in `todos/views.py`
2. Add URL pattern in `todos/urls.py`
3. Create template in `templates/todos/`
4. Test the new view

### Debugging Tips

```bash
# Check for errors
uv run python manage.py check

# Validate templates
uv run python manage.py validate_templates

# Show SQL for a migration
uv run python manage.py sqlmigrate todos 0001

# Open Django shell for debugging
uv run python manage.py shell
```

---

## Production Deployment Checklist

- [ ] Set `DEBUG = False` in settings.py
- [ ] Configure `ALLOWED_HOSTS` in settings.py
- [ ] Set strong `SECRET_KEY` (use environment variable)
- [ ] Use PostgreSQL/MySQL instead of SQLite
- [ ] Run `collectstatic` for static files
- [ ] Set up proper logging
- [ ] Enable HTTPS
- [ ] Configure CSRF and security settings
- [ ] Set up backups for database
- [ ] Use environment variables for sensitive data

---

## Quick Reference

### Model Query Examples
```python
# Get all TODOs
Todo.objects.all()

# Get completed TODOs
Todo.objects.filter(is_completed=True)

# Get overdue TODOs
from datetime import date
Todo.objects.filter(is_completed=False, due_date__lt=date.today())

# Get high priority TODOs
Todo.objects.filter(priority='HIGH')

# Count TODOs
Todo.objects.count()

# Get a specific TODO
Todo.objects.get(pk=1)
```

---

## Need Help?

- Django Documentation: https://docs.djangoproject.com/
- Bootstrap Docs: https://getbootstrap.com/docs/
- Python Documentation: https://docs.python.org/

---

**Happy Coding! 🎉**

