# Django TODO App

A modern, feature-rich TODO application built with Django 5.2, featuring a beautiful UI and comprehensive task management capabilities.

## ✨ Features

### Core Functionality
- ✅ **Create TODOs** - Add new tasks with titles, descriptions, due dates, and priority levels
- ✏️ **Edit TODOs** - Update task details at any time
- 🗑️ **Delete TODOs** - Remove tasks with confirmation dialog
- ✔️ **Mark Complete** - Toggle completion status with a single click
- 📅 **Due Dates** - Set and track deadlines for your tasks
- 🚨 **Overdue Detection** - Automatic visual indicators for overdue tasks

### Advanced Features
- 🔍 **Search** - Find tasks by title or description
- 🎯 **Filter by Status** - View all, pending, completed, or overdue tasks
- 🏷️ **Filter by Priority** - Filter by High, Medium, or Low priority
- 📊 **Sorting** - Sort by date, priority, title, or completion status
- 📈 **Statistics Dashboard** - Real-time counts of total, pending, completed, and overdue tasks
- 🎨 **Modern UI** - Beautiful, responsive design with smooth animations

### Design & UX
- 📱 **Fully Responsive** - Works perfectly on desktop, tablet, and mobile
- 🎭 **Color-Coded** - Visual priority and status indicators
- 💫 **Smooth Animations** - Polished user experience
- 🌈 **Modern Gradient Design** - Beautiful purple/indigo theme
- ⚡ **Fast & Intuitive** - Auto-submit filters, instant feedback

## 🛠️ Tech Stack

- **Backend:** Django 5.2.8
- **Frontend:** HTML5, CSS3, JavaScript
- **UI Framework:** Bootstrap 5.3.2
- **Icons:** Bootstrap Icons 1.11.1
- **Fonts:** Google Fonts (Inter)
- **Database:** SQLite (default)
- **Package Manager:** uv

## 📦 Installation

### Prerequisites
- Python 3.13.4 or higher
- uv package manager

### Setup Steps

1. **Clone the repository** (if from git)
   ```bash
   cd /home/paulo/Projects/git/ai-dev-tool-zoomcamp/Django-ToDos
   ```

2. **Install dependencies** (already done)
   ```bash
   uv add django
   ```

3. **Create database migrations**
   ```bash
   uv run python manage.py makemigrations
   uv run python manage.py migrate
   ```

4. **Create a superuser** (optional, for admin access)
   ```bash
   uv run python manage.py createsuperuser
   ```
   Follow the prompts to create your admin account.

5. **Run the development server**
   ```bash
   uv run python manage.py runserver
   ```

6. **Access the application**
   - Main App: http://127.0.0.1:8000/
   - Admin Panel: http://127.0.0.1:8000/admin/

## 📂 Project Structure

```
Django-ToDos/
├── config/                 # Project configuration
│   ├── settings.py        # Django settings
│   ├── urls.py            # Main URL configuration
│   └── wsgi.py            # WSGI configuration
├── todos/                 # Main TODO app
│   ├── models.py          # Todo model
│   ├── views.py           # View functions
│   ├── forms.py           # Form classes
│   ├── urls.py            # App URL patterns
│   └── admin.py           # Admin configuration
├── templates/             # HTML templates
│   ├── base.html          # Base template
│   ├── home.html          # Main TODO list
│   ├── 404.html           # Custom 404 page
│   └── todos/             # App-specific templates
│       ├── todo_form.html           # Create/Edit form
│       ├── todo_detail.html         # Detail view
│       └── todo_confirm_delete.html # Delete confirmation
├── manage.py              # Django management script
├── pyproject.toml         # Project dependencies
└── README.md              # This file
```

## 🎯 Usage Guide

### Creating a TODO
1. Click **"New TODO"** in the navigation or on the home page
2. Fill in the form:
   - **Title** (required): Brief description of the task
   - **Description** (optional): Additional details
   - **Due Date** (optional): Set a deadline
   - **Priority**: Choose High, Medium, or Low
3. Click **"Create TODO"** to save

### Viewing TODOs
- **List View**: See all your TODOs on the home page
- **Detail View**: Click **"View"** on any TODO card for full details
- **Statistics**: View counts at the top of the home page

### Editing a TODO
1. Click **"Edit"** on a TODO card or from the detail view
2. Modify any fields
3. Optionally mark as completed
4. Click **"Update TODO"** to save changes

### Marking Complete/Incomplete
- **Quick Toggle**: Click the checkbox on any TODO card
- **From Edit Page**: Check/uncheck "Mark as completed"
- **From Detail Page**: Click "Mark as Complete/Incomplete" button

### Deleting a TODO
1. Click **"Delete"** on a TODO card or from the detail view
2. Review the confirmation page
3. Click **"Yes, Delete This TODO"** to confirm
4. Or click **"Cancel & Go Back"** to abort

### Filtering & Searching
- **Status Filter**: All / Pending / Completed / Overdue
- **Priority Filter**: All / High / Medium / Low
- **Sort**: By date, priority, title, or status
- **Search**: Type keywords to search titles and descriptions
- **Clear Filters**: Reset all filters to default

## 🎨 Features Highlight

### Priority Levels
- 🔴 **High**: Red badge - Urgent tasks
- 🟡 **Medium**: Yellow badge - Normal priority (default)
- 🔵 **Low**: Blue badge - Can wait

### Status Indicators
- ✅ **Completed**: Green background, strikethrough title
- ⏰ **Pending**: Default styling
- ⚠️ **Overdue**: Red background, warning badge

### Admin Interface
Access the admin panel at `/admin/` with your superuser credentials:
- Manage TODOs with a professional interface
- Bulk actions (mark multiple as complete/incomplete)
- Advanced filtering and search
- Color-coded priority and status badges
- Detailed statistics

## 🚀 Advanced Usage

### Custom Sorting
Use the sort dropdown to organize your TODOs:
- **Newest First**: Default, shows recent TODOs first
- **Oldest First**: See older TODOs at the top
- **Due Date**: Sort by approaching deadlines
- **Priority**: High priority items first
- **Title**: Alphabetical order

### Keyboard Shortcuts
- **ESC** on delete page: Cancel and go back
- Auto-submit on filter changes for quick navigation

### Mobile Usage
- Fully responsive design
- Touch-friendly buttons and checkboxes
- Optimized layouts for small screens
- Hamburger menu for navigation

## 🔧 Configuration

### Settings Location
Main settings: `config/settings.py`

### Database
Default: SQLite (`db.sqlite3`)

To use PostgreSQL or MySQL, update `DATABASES` in `settings.py`

### Static Files
- Static URL: `/static/`
- Template directory: `templates/`

### Debug Mode
Currently: `DEBUG = True` (for development)
For production, set `DEBUG = False` and configure `ALLOWED_HOSTS`

## 📝 Model Schema

### Todo Model Fields
- `title` (CharField): Task title (max 200 characters)
- `description` (TextField): Detailed description (optional)
- `due_date` (DateField): Deadline (optional)
- `priority` (CharField): LOW, MEDIUM, or HIGH
- `is_completed` (BooleanField): Completion status
- `completed_at` (DateTimeField): Completion timestamp
- `created_at` (DateTimeField): Creation timestamp
- `updated_at` (DateTimeField): Last update timestamp

### Model Methods
- `is_overdue`: Property to check if TODO is overdue
- `mark_completed()`: Mark as complete with timestamp
- `mark_incomplete()`: Mark as incomplete and clear timestamp

## 🎓 Development

### Running Tests
```bash
uv run python manage.py test todos
```

### Creating Migrations
```bash
uv run python manage.py makemigrations
```

### Applying Migrations
```bash
uv run python manage.py migrate
```

### Collect Static Files (for production)
```bash
uv run python manage.py collectstatic
```

## 🤝 Contributing

This is a learning project for the AI Dev Tool Zoomcamp. Feel free to:
- Add new features
- Improve the UI
- Fix bugs
- Enhance documentation

## 📄 License

This project is created for educational purposes.

## 🙏 Acknowledgments

- Built with Django
- UI inspired by modern design principles
- Icons by Bootstrap Icons
- Fonts by Google Fonts

---

**Made with ❤️ for the AI Dev Tool Zoomcamp**

