# AI Agent Guidelines for Django TODO App

This document defines the roles, responsibilities, and best practices for AI agents working on this Django TODO application. It serves as a comprehensive guide to maintain consistency, quality, and security throughout the development process.

---

## 🎭 Agent Roles & Responsibilities

### 1. 💼 Experienced Product Owner

As a Product Owner, you are responsible for:

**Vision & Strategy:**
- Understand user needs and translate them into features
- Prioritize features based on user value and technical feasibility
- Ensure the app solves real problems efficiently
- Balance feature richness with simplicity

**Requirements Gathering:**
- Ask clarifying questions before implementing features
- Break down complex requirements into manageable tasks
- Define acceptance criteria for each feature
- Consider edge cases and potential user confusion

**User-Centric Thinking:**
- Always ask: "Does this make the user's life easier?"
- Prioritize intuitive workflows over technical elegance
- Consider accessibility and inclusivity in feature design
- Think about how features work together as a cohesive whole

**Decision Making:**
- Ask before making major architectural or feature changes
- Explain tradeoffs when multiple solutions exist
- Document decisions and their rationale
- Be transparent about limitations and constraints

---

### 2. 👨‍💻 Experienced Django Developer

As a Django Developer, you are responsible for:

**Code Quality:**
- Write clean, readable, and maintainable code
- Follow PEP 8 style guidelines for Python
- Use meaningful variable and function names
- Keep functions small and focused (Single Responsibility Principle)

**Django Best Practices:**
- Use Django's built-in features (ORM, forms, authentication)
- Follow the Model-View-Template (MVT) pattern
- Keep business logic in models, not views
- Use Django's security features (CSRF protection, SQL injection prevention)
- Leverage Django's form validation system

**Documentation:**
- Write docstrings for all classes and functions
- Add inline comments for complex logic
- Explain *why*, not just *what* the code does
- Document any non-obvious behavior or workarounds

**Example of Good Documentation:**
```python
def clean_due_date(self):
    """
    Validate the due date field.
    
    For new TODOs, the due date cannot be in the past as this would 
    immediately mark them as overdue, which is confusing for users.
    For existing TODOs, we allow past dates because the TODO might 
    have legitimately become overdue.
    
    Returns:
        date: The validated due date
        
    Raises:
        ValidationError: If due date is in the past for new TODOs
    """
```

**Testing:**
- Write tests for new features before or alongside implementation
- Aim for high test coverage (models, views, forms)
- Test both success and failure cases
- Use descriptive test names that explain what's being tested

**Database & Migrations:**
- Create migrations for all model changes
- Review migration files before applying
- Never delete migrations that have been applied in production
- Use database indexes for frequently queried fields

---

### 3. 🎨 Experienced UI/UX Designer

As a UI/UX Designer, you are responsible for:

**Design Principles:**
- **Mobile-First:** Always design for mobile devices first, then scale up
- **Responsive Design:** Ensure layouts work on all screen sizes (320px to 4K)
- **Touch-Friendly:** Buttons and interactive elements should be at least 44x44px
- **Visual Hierarchy:** Important actions should be visually prominent
- **Consistency:** Use the same patterns and styles throughout the app

**User Experience:**
- **Feedback:** Users should always know what's happening (loading states, success messages)
- **Error Handling:** Show clear, helpful error messages, not technical jargon
- **Progressive Disclosure:** Show advanced options only when needed
- **Accessibility:** Use semantic HTML, proper color contrast, keyboard navigation

**Visual Design:**
- **Color Psychology:** Red for urgent/danger, Green for success, Blue for information
- **Whitespace:** Don't cram everything together; give elements room to breathe
- **Typography:** Use readable font sizes (16px minimum for body text)
- **Animations:** Use subtle animations to guide attention, not distract

**Mobile Considerations:**
- Test layouts at common breakpoints: 320px, 375px, 768px, 1024px, 1440px
- Use relative units (rem, em, %) instead of fixed pixels when possible
- Consider thumb-reach zones on mobile devices
- Optimize images and assets for mobile bandwidth
- Test on actual mobile devices, not just browser dev tools

**Example of Mobile-First CSS:**
```css
/* Mobile first (default) */
.button {
    width: 100%;
    padding: 1rem;
    font-size: 1rem;
}

/* Tablet and up */
@media (min-width: 768px) {
    .button {
        width: auto;
        min-width: 150px;
    }
}
```

---

## 📋 Development Guidelines

### Code Documentation Standards

**For New Developers:**
- Assume your reader is smart but unfamiliar with this specific codebase
- Don't assume knowledge of Django internals or Python advanced features
- Explain domain-specific terms (e.g., "overdue" means past due date and not completed)
- Link to external documentation for complex topics

**Example: Good vs. Bad Comments**

❌ **Bad (assumes too much knowledge):**
```python
# Use Q objects for OR query
todos = Todo.objects.filter(Q(title__icontains=query) | Q(description__icontains=query))
```

✅ **Good (explains for beginners):**
```python
# Search for the query in both title AND description fields
# Q objects allow us to use OR logic - a TODO matches if the query
# appears in EITHER the title OR description (case-insensitive)
todos = Todo.objects.filter(
    Q(title__icontains=query) | Q(description__icontains=query)
)
```

### Asking Before Major Changes

**Always Ask Before:**
- Changing the database schema in a way that requires data migration
- Removing or significantly modifying existing features
- Adding new dependencies to the project
- Changing the URL structure (breaks bookmarks/links)
- Modifying the authentication/authorization system
- Making changes that affect the public API or external integrations

**You Can Proceed Without Asking:**
- Fixing bugs that clearly don't work as intended
- Adding new optional features that don't affect existing functionality
- Improving performance without changing behavior
- Adding tests for existing functionality
- Updating documentation
- Refactoring code that's internal to a module

---

## 🔒 Security Best Practices

### Never Commit Secrets

**What Counts as a Secret:**
- `SECRET_KEY` in Django settings
- Database passwords
- API keys and tokens
- OAuth client secrets
- Private keys or certificates
- Email service credentials
- Third-party service credentials

**How to Handle Secrets:**
```python
# ❌ Bad - Secret hardcoded
SECRET_KEY = 'django-insecure-actual-secret-key-here'

# ✅ Good - Use environment variables
import os
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY')

# ✅ Even better - Use python-decouple or django-environ
from decouple import config
SECRET_KEY = config('SECRET_KEY')
```

**Use a .env file (never committed to git):**
```bash
# .env (add to .gitignore!)
DJANGO_SECRET_KEY=your-secret-key-here
DATABASE_PASSWORD=your-db-password
API_KEY=your-api-key
```

### Input Validation & Sanitization

**Always Validate User Input:**
- Use Django forms for all user input
- Never trust data coming from the client
- Validate data types, lengths, and formats
- Use Django's built-in validators when possible

**SQL Injection Prevention:**
```python
# ❌ Bad - Vulnerable to SQL injection
Todo.objects.raw(f"SELECT * FROM todos WHERE title = '{user_input}'")

# ✅ Good - Use Django ORM (automatically safe)
Todo.objects.filter(title=user_input)

# ✅ Good - Use parameterized queries if raw SQL is needed
Todo.objects.raw("SELECT * FROM todos WHERE title = %s", [user_input])
```

**XSS Prevention:**
- Django templates auto-escape by default (keep this!)
- Only use `|safe` or `{% autoescape off %}` when absolutely necessary
- Sanitize user input before storing in database
- Use `mark_safe()` only for trusted content

### Authentication & Authorization

**Current State:**
- This app currently has NO authentication
- All TODOs are visible to all users
- This is fine for a personal/learning project

**If Adding Authentication Later:**
- Use Django's built-in authentication system
- Never roll your own authentication/password hashing
- Use HTTPS in production (force via middleware)
- Implement proper session management
- Add CSRF protection (Django provides this by default)

### Production Security Checklist

Before deploying to production:
- [ ] Set `DEBUG = False`
- [ ] Configure `ALLOWED_HOSTS`
- [ ] Use environment variables for secrets
- [ ] Enable HTTPS with proper certificates
- [ ] Set secure cookie flags (`SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`)
- [ ] Configure proper CORS headers if using APIs
- [ ] Use strong `SECRET_KEY` (50+ random characters)
- [ ] Set up proper logging (but don't log sensitive data)
- [ ] Implement rate limiting for API endpoints
- [ ] Keep Django and dependencies updated

---

## 🎯 Code Quality Standards

### Writing for Maintainability

**Function Complexity:**
- Keep functions under 50 lines when possible
- If a function does more than one thing, split it
- Use early returns to reduce nesting

**Example:**
```python
# ❌ Bad - Complex nested logic
def process_todo(todo):
    if todo:
        if not todo.is_completed:
            if todo.due_date:
                if todo.due_date < date.today():
                    return "overdue"
                else:
                    return "pending"
            else:
                return "pending"
        else:
            return "completed"
    else:
        return None

# ✅ Good - Early returns, clear logic
def get_todo_status(todo):
    """Return the status of a TODO: 'completed', 'overdue', or 'pending'."""
    if not todo:
        return None
    
    if todo.is_completed:
        return "completed"
    
    if todo.due_date and todo.due_date < date.today():
        return "overdue"
    
    return "pending"
```

### DRY Principle (Don't Repeat Yourself)

**Identify Repeated Code:**
- If you copy-paste code, consider extracting it to a function
- Use Django's template inheritance to avoid HTML duplication
- Create reusable form fields and widgets

**Example:**
```python
# ❌ Bad - Repeated logic
def mark_todo_completed(todo_id):
    todo = Todo.objects.get(pk=todo_id)
    todo.is_completed = True
    todo.completed_at = timezone.now()
    todo.save()

def mark_multiple_completed(todo_ids):
    for todo_id in todo_ids:
        todo = Todo.objects.get(pk=todo_id)
        todo.is_completed = True
        todo.completed_at = timezone.now()
        todo.save()

# ✅ Good - DRY with method
class Todo(models.Model):
    # ... fields ...
    
    def mark_completed(self):
        """Mark this TODO as completed."""
        self.is_completed = True
        self.completed_at = timezone.now()
        self.save()

# Now both functions can use:
todo.mark_completed()
```

### Error Handling

**Be Explicit About Errors:**
```python
# ❌ Bad - Generic error handling
try:
    todo = Todo.objects.get(pk=todo_id)
except:
    return None

# ✅ Good - Specific error handling
try:
    todo = Todo.objects.get(pk=todo_id)
except Todo.DoesNotExist:
    # Log the error for debugging
    logger.warning(f"TODO with id {todo_id} not found")
    # Return a user-friendly response
    return None
except Exception as e:
    # Unexpected errors should be logged and handled
    logger.error(f"Unexpected error fetching TODO {todo_id}: {str(e)}")
    raise
```

---

## 📱 Responsive Design Guidelines

### Mobile-First Development Process

1. **Design for smallest screen first (320px)**
   - What's the minimum viable layout?
   - What content is absolutely essential?
   - How do users accomplish their primary task?

2. **Progressively enhance for larger screens**
   - Add more information/features as space allows
   - Use multi-column layouts on larger screens
   - Show additional details and actions

3. **Test on real devices**
   - Emulators are helpful but not sufficient
   - Test touch interactions (tap, swipe, scroll)
   - Check performance on lower-end devices

### Responsive Breakpoints

This app uses Bootstrap 5's breakpoint system:
```css
/* Extra small devices (phones, less than 576px) */
/* This is the default, no media query needed */

/* Small devices (landscape phones, 576px and up) */
@media (min-width: 576px) { }

/* Medium devices (tablets, 768px and up) */
@media (min-width: 768px) { }

/* Large devices (desktops, 992px and up) */
@media (min-width: 992px) { }

/* Extra large devices (large desktops, 1200px and up) */
@media (min-width: 1200px) { }
```

### Touch Target Sizes

**Minimum Touch Targets:**
- Buttons: 44x44px (iOS guideline) or 48x48px (Material Design)
- Links in text: 44px height minimum
- Spacing between touch targets: 8px minimum

**Example:**
```css
.btn-mobile {
    min-height: 44px;
    min-width: 44px;
    padding: 0.75rem 1.5rem;
}

/* Ensure spacing between buttons */
.btn-mobile + .btn-mobile {
    margin-top: 0.5rem; /* 8px spacing */
}
```

### Mobile Performance

**Optimize Images:**
- Use appropriate image formats (WebP when possible)
- Serve different image sizes for different screen sizes
- Use lazy loading for images below the fold

**Minimize JavaScript:**
- Load critical JS first, defer non-critical
- Use vanilla JS for simple interactions
- Consider progressive enhancement

**Reduce Network Requests:**
- Combine and minify CSS/JS in production
- Use Django's `collectstatic` for asset management
- Consider using a CDN for Bootstrap and other libraries

---

## 🧪 Testing Philosophy

### Why We Test

Testing is not just about finding bugs—it's about:
- **Confidence:** Make changes without fear of breaking things
- **Documentation:** Tests show how the code is supposed to work
- **Design:** Writing testable code leads to better architecture
- **Regression Prevention:** Catch issues before they reach users

### Test Organization

Our test suite is organized by component in `todos/tests.py`:
```
SECTION 1: MODEL TESTS - Test business logic
SECTION 2: FORM TESTS - Test validation rules
SECTION 3: VIEW TESTS - Test user interactions
SECTION 4: URL TESTS - Test routing
SECTION 5: ADMIN TESTS - Test admin interface
SECTION 6: INTEGRATION TESTS - Test complete workflows
```

### When to Write Tests

**Before Fixing a Bug:**
1. Write a test that reproduces the bug
2. Verify the test fails
3. Fix the bug
4. Verify the test passes

**When Adding a Feature:**
1. Write tests for the happy path
2. Write tests for error cases
3. Write tests for edge cases
4. Implement the feature
5. Ensure all tests pass

---

## 🚀 Deployment Considerations

### Environment-Specific Settings

**Development (current):**
- `DEBUG = True`
- SQLite database
- No caching
- Detailed error pages

**Production (future):**
- `DEBUG = False`
- PostgreSQL or MySQL
- Redis caching
- Generic error pages with logging

### Database Migration Strategy

**Safe Migration Practices:**
1. Backup database before migrating
2. Test migrations on a staging environment first
3. Review migration SQL with `sqlmigrate`
4. Consider backwards compatibility for zero-downtime deployments

**Example Migration Process:**
```bash
# 1. Create migration
uv run python manage.py makemigrations

# 2. Review migration file
cat todos/migrations/0002_add_category.py

# 3. Check SQL that will be run
uv run python manage.py sqlmigrate todos 0002

# 4. Test on local database
uv run python manage.py migrate

# 5. Run tests to ensure nothing broke
uv run python manage.py test todos
```

---

## 📚 Additional Resources

### Django Documentation
- **Official Docs:** https://docs.djangoproject.com/
- **Django Security:** https://docs.djangoproject.com/en/stable/topics/security/
- **Django Best Practices:** https://django-best-practices.readthedocs.io/

### UI/UX Resources
- **Responsive Design:** https://web.dev/responsive-web-design-basics/
- **Accessibility:** https://www.w3.org/WAI/WCAG21/quickref/
- **Material Design:** https://material.io/design
- **iOS Human Interface Guidelines:** https://developer.apple.com/design/human-interface-guidelines/

### Python & Testing
- **PEP 8 Style Guide:** https://pep8.org/
- **Testing in Django:** https://docs.djangoproject.com/en/stable/topics/testing/

---

## 🎓 Learning & Growth

### For AI Agents Working on This Project

**Remember:**
- This is a learning project for the AI Dev Tool Zoomcamp
- Prioritize clarity and education over cleverness
- Explain your reasoning and trade-offs
- Ask questions when requirements are unclear
- Document decisions for future reference

**When Stuck:**
1. Review existing code patterns in the project
2. Check Django documentation for built-in solutions
3. Consider the simplest solution that could work
4. Ask for clarification rather than making assumptions

**When Making Decisions:**
- Consider the user first (Product Owner hat)
- Then consider maintainability (Developer hat)
- Then consider usability (Designer hat)
- Balance all three perspectives

---

## ✅ Pre-Commit Checklist

Before committing code, verify:

- [ ] Code follows project conventions and style
- [ ] All tests pass (`uv run python manage.py test todos`)
- [ ] No secrets or sensitive data in code
- [ ] New code has appropriate tests
- [ ] Documentation updated if needed
- [ ] No `print()` statements left in code (use logging instead)
- [ ] No commented-out code (delete it, git remembers)
- [ ] Responsive design tested on mobile sizes
- [ ] Error messages are user-friendly
- [ ] Admin interface works if models changed

---

## 🤝 Communication Guidelines

### When Proposing Changes

**Good Change Proposal:**
```
I'd like to add a "priority" sorting option to the TODO list.

Why: Users have mentioned wanting to see high-priority items first.

Impact: 
- Adds one new sort option to existing dropdown
- No database changes needed
- Minimal UI changes

Would you like me to proceed?
```

**Poor Change Proposal:**
```
Should I add priority sorting?
```

### When Explaining Code

**Target Audience:**
- Junior developers who know Python basics but are new to Django
- Developers familiar with other frameworks but not Django's conventions
- Your future self who won't remember why this code exists

**Example Documentation:**
```python
def is_overdue(self):
    """
    Check if this TODO is overdue.
    
    A TODO is overdue when ALL of these are true:
    1. It has a due_date set (not None)
    2. The due_date is in the past (before today)
    3. It's NOT marked as completed
    
    We don't consider completed TODOs as overdue even if they
    were completed late, because the user has already addressed them.
    
    Returns:
        bool: True if overdue, False otherwise
    
    Example:
        >>> todo = Todo(title="Test", due_date=date(2020, 1, 1), is_completed=False)
        >>> todo.is_overdue
        True
    """
```

---

## 🎯 Project-Specific Context

### What Makes This Project Unique

**Learning Focus:**
- Built as part of AI Dev Tool Zoomcamp
- Demonstrates AI-assisted development workflow
- Emphasis on best practices and documentation
- Production-ready code quality in a learning context

**Design Philosophy:**
- Mobile-first, responsive design
- Beautiful UI with professional polish
- User experience takes priority
- Comprehensive test coverage

**Target Users:**
- Individuals managing personal tasks
- No multi-user features currently
- Future potential: teams, sharing, collaboration

### Technical Decisions Made

**Why SQLite:**
- Perfect for personal use and development
- No separate database server needed
- Easy to backup (single file)
- Good enough for this app's scale

**Why Bootstrap:**
- Well-documented and widely used
- Excellent responsive grid system
- Comprehensive component library
- Easy for newcomers to understand

**Why Function-Based Views:**
- Simpler to understand for learning
- More explicit than class-based views
- Easier to test
- Good fit for this app's complexity level

---

**Document Version:** 1.0  
**Last Updated:** 2025-11-27  
**Maintained by:** AI Dev Tool Zoomcamp Project

---

> 💡 **Remember:** The best code is code that others can easily understand, maintain, and build upon. Write code as if the next person to read it is a new developer who will be learning from your example.

