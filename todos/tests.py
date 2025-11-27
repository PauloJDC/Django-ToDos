"""
===============================================================================
TODO APP - COMPREHENSIVE TEST SUITE
===============================================================================

This file contains tests for the TODO application organized by component:
    1. MODEL TESTS - Test Todo model, fields, properties, and methods
    2. FORM TESTS - Test TodoForm and TodoFilterForm validation
    3. VIEW TESTS - Test all view functions and their behavior
    4. URL TESTS - Test URL routing and reverse lookups
    5. ADMIN TESTS - Test admin interface configuration
    6. INTEGRATION TESTS - Test end-to-end workflows

Test Priority Levels:
    🔴 CRITICAL - Core functionality that must work
    🟡 IMPORTANT - Key features that should work
    🟢 NICE TO HAVE - Additional features and edge cases

===============================================================================
"""

from django.test import TestCase, Client
from django.urls import reverse, resolve
from django.utils import timezone
from django.contrib.admin.sites import AdminSite
from datetime import date, timedelta
import json

from .models import Todo
from .forms import TodoForm, TodoFilterForm
from .views import (
    todo_list, todo_create, todo_edit, 
    todo_delete, todo_toggle, todo_detail
)
from .admin import TodoAdmin


# ============================================================================
# SECTION 1: MODEL TESTS
# ============================================================================
# Tests for the Todo model including:
# - CRUD operations
# - Field validation
# - Properties (is_overdue)
# - Methods (mark_completed, mark_incomplete)
# - Database behavior
# ============================================================================

class TodoModelTests(TestCase):
    """Test suite for Todo model"""
    
    def setUp(self):
        """Set up test data that will be used across multiple tests"""
        self.todo = Todo.objects.create(
            title="Test TODO",
            description="Test Description",
            priority="MEDIUM"
        )
    
    # ------------------------------------------------------------------------
    # 🔴 CRITICAL: Basic CRUD Operations
    # ------------------------------------------------------------------------
    
    def test_create_todo_with_all_fields(self):
        """Test creating a TODO with all fields populated"""
        todo = Todo.objects.create(
            title="Complete TODO",
            description="This is a complete TODO with all fields",
            due_date=date.today() + timedelta(days=7),
            priority="HIGH",
            is_completed=False
        )
        
        self.assertEqual(todo.title, "Complete TODO")
        self.assertEqual(todo.description, "This is a complete TODO with all fields")
        self.assertEqual(todo.priority, "HIGH")
        self.assertFalse(todo.is_completed)
        self.assertIsNotNone(todo.created_at)
        self.assertIsNotNone(todo.updated_at)
    
    def test_create_todo_with_only_required_fields(self):
        """Test creating a TODO with only required fields (title)"""
        todo = Todo.objects.create(title="Minimal TODO")
        
        self.assertEqual(todo.title, "Minimal TODO")
        self.assertIsNone(todo.description)
        self.assertIsNone(todo.due_date)
        self.assertEqual(todo.priority, "MEDIUM")  # Default value
        self.assertFalse(todo.is_completed)  # Default value
    
    def test_update_todo(self):
        """Test updating an existing TODO"""
        self.todo.title = "Updated TODO"
        self.todo.priority = "HIGH"
        self.todo.save()
        
        updated_todo = Todo.objects.get(pk=self.todo.pk)
        self.assertEqual(updated_todo.title, "Updated TODO")
        self.assertEqual(updated_todo.priority, "HIGH")
    
    def test_delete_todo(self):
        """Test deleting a TODO"""
        todo_id = self.todo.pk
        self.todo.delete()
        
        with self.assertRaises(Todo.DoesNotExist):
            Todo.objects.get(pk=todo_id)
    
    def test_todo_string_representation(self):
        """Test __str__ method returns title"""
        self.assertEqual(str(self.todo), "Test TODO")
    
    # ------------------------------------------------------------------------
    # 🔴 CRITICAL: Field Validation
    # ------------------------------------------------------------------------
    
    def test_title_max_length(self):
        """Test that title respects max_length of 200 characters"""
        max_length = Todo._meta.get_field('title').max_length
        self.assertEqual(max_length, 200)
    
    def test_title_cannot_be_empty(self):
        """Test that title is required (validated at form level, not model)"""
        # Django model allows empty strings, but form validation prevents it
        # Testing that we can't create via form (which is the normal path)
        from .forms import TodoForm
        form = TodoForm(data={'title': ''})
        self.assertFalse(form.is_valid())
        self.assertIn('title', form.errors)
    
    def test_description_can_be_null(self):
        """Test that description can be null"""
        todo = Todo.objects.create(title="Test", description=None)
        self.assertIsNone(todo.description)
    
    def test_priority_choices(self):
        """Test that priority field has correct choices"""
        valid_priorities = ['LOW', 'MEDIUM', 'HIGH']
        
        for priority in valid_priorities:
            todo = Todo.objects.create(
                title=f"Test {priority}",
                priority=priority
            )
            self.assertEqual(todo.priority, priority)
    
    def test_default_values(self):
        """Test that default values are set correctly"""
        todo = Todo.objects.create(title="Default Test")
        
        self.assertEqual(todo.priority, "MEDIUM")
        self.assertFalse(todo.is_completed)
        self.assertIsNone(todo.completed_at)
    
    # ------------------------------------------------------------------------
    # 🔴 CRITICAL: is_overdue Property
    # ------------------------------------------------------------------------
    
    def test_is_overdue_returns_true_when_past_due_and_not_completed(self):
        """Test is_overdue returns True for overdue incomplete TODOs"""
        todo = Todo.objects.create(
            title="Overdue TODO",
            due_date=date.today() - timedelta(days=1),
            is_completed=False
        )
        
        self.assertTrue(todo.is_overdue)
    
    def test_is_overdue_returns_false_when_completed(self):
        """Test is_overdue returns False when TODO is completed"""
        todo = Todo.objects.create(
            title="Completed TODO",
            due_date=date.today() - timedelta(days=1),
            is_completed=True
        )
        
        self.assertFalse(todo.is_overdue)
    
    def test_is_overdue_returns_false_when_no_due_date(self):
        """Test is_overdue returns False when no due date is set"""
        todo = Todo.objects.create(
            title="No Due Date",
            due_date=None,
            is_completed=False
        )
        
        self.assertFalse(todo.is_overdue)
    
    def test_is_overdue_returns_false_when_due_date_in_future(self):
        """Test is_overdue returns False when due date is in the future"""
        todo = Todo.objects.create(
            title="Future TODO",
            due_date=date.today() + timedelta(days=7),
            is_completed=False
        )
        
        self.assertFalse(todo.is_overdue)
    
    def test_is_overdue_returns_false_when_due_date_is_today(self):
        """Test is_overdue returns False when due date is today"""
        todo = Todo.objects.create(
            title="Due Today",
            due_date=date.today(),
            is_completed=False
        )
        
        self.assertFalse(todo.is_overdue)
    
    # ------------------------------------------------------------------------
    # 🔴 CRITICAL: mark_completed and mark_incomplete Methods
    # ------------------------------------------------------------------------
    
    def test_mark_completed_sets_is_completed_true(self):
        """Test mark_completed() sets is_completed to True"""
        self.assertFalse(self.todo.is_completed)
        
        self.todo.mark_completed()
        
        self.assertTrue(self.todo.is_completed)
    
    def test_mark_completed_sets_completed_at_timestamp(self):
        """Test mark_completed() sets completed_at timestamp"""
        self.assertIsNone(self.todo.completed_at)
        
        self.todo.mark_completed()
        
        self.assertIsNotNone(self.todo.completed_at)
        self.assertAlmostEqual(
            self.todo.completed_at,
            timezone.now(),
            delta=timedelta(seconds=1)
        )
    
    def test_mark_incomplete_sets_is_completed_false(self):
        """Test mark_incomplete() sets is_completed to False"""
        self.todo.mark_completed()
        self.assertTrue(self.todo.is_completed)
        
        self.todo.mark_incomplete()
        
        self.assertFalse(self.todo.is_completed)
    
    def test_mark_incomplete_clears_completed_at(self):
        """Test mark_incomplete() clears completed_at timestamp"""
        self.todo.mark_completed()
        self.assertIsNotNone(self.todo.completed_at)
        
        self.todo.mark_incomplete()
        
        self.assertIsNone(self.todo.completed_at)
    
    def test_mark_completed_updates_timestamp_if_called_again(self):
        """Test mark_completed() updates timestamp if called multiple times"""
        self.todo.mark_completed()
        first_completed_at = self.todo.completed_at
        
        # Wait a tiny bit and mark completed again
        import time
        time.sleep(0.01)
        self.todo.mark_completed()
        
        self.assertGreaterEqual(self.todo.completed_at, first_completed_at)
    
    # ------------------------------------------------------------------------
    # 🟡 IMPORTANT: Database Behavior
    # ------------------------------------------------------------------------
    
    def test_created_at_auto_set_on_creation(self):
        """Test that created_at is automatically set when TODO is created"""
        todo = Todo.objects.create(title="Timestamp Test")
        
        self.assertIsNotNone(todo.created_at)
        self.assertAlmostEqual(
            todo.created_at,
            timezone.now(),
            delta=timedelta(seconds=1)
        )
    
    def test_updated_at_auto_updated_on_save(self):
        """Test that updated_at is automatically updated when TODO is saved"""
        original_updated_at = self.todo.updated_at
        
        import time
        time.sleep(0.01)
        self.todo.title = "Updated"
        self.todo.save()
        
        self.assertGreater(self.todo.updated_at, original_updated_at)
    
    def test_default_ordering_newest_first(self):
        """Test that TODOs are ordered by creation date (newest first)"""
        # Create multiple TODOs
        todo1 = Todo.objects.create(title="First")
        import time
        time.sleep(0.01)
        todo2 = Todo.objects.create(title="Second")
        time.sleep(0.01)
        todo3 = Todo.objects.create(title="Third")
        
        todos = list(Todo.objects.all())
        
        # Should be in reverse chronological order
        self.assertEqual(todos[0].title, "Third")
        self.assertEqual(todos[1].title, "Second")
        self.assertEqual(todos[2].title, "First")


# ============================================================================
# SECTION 2: FORM TESTS
# ============================================================================
# Tests for TodoForm and TodoFilterForm including:
# - Validation rules
# - Save behavior
# - Widget attributes
# - Field requirements
# ============================================================================

class TodoFormTests(TestCase):
    """Test suite for TodoForm"""
    
    # ------------------------------------------------------------------------
    # 🔴 CRITICAL: Form Validation
    # ------------------------------------------------------------------------
    
    def test_form_valid_with_all_fields(self):
        """Test form is valid with all fields filled"""
        form_data = {
            'title': 'Test TODO',
            'description': 'Test Description',
            'due_date': date.today() + timedelta(days=7),
            'priority': 'HIGH',
            'is_completed': False
        }
        form = TodoForm(data=form_data)
        
        self.assertTrue(form.is_valid())
    
    def test_form_valid_with_only_required_fields(self):
        """Test form is valid with only required fields (title)"""
        form_data = {
            'title': 'Test TODO',
            'priority': 'MEDIUM'  # Priority is required by form
        }
        form = TodoForm(data=form_data)
        
        self.assertTrue(form.is_valid())
    
    def test_form_invalid_with_empty_title(self):
        """Test form is invalid when title is empty"""
        form_data = {'title': ''}
        form = TodoForm(data=form_data)
        
        self.assertFalse(form.is_valid())
        self.assertIn('title', form.errors)
    
    def test_form_invalid_with_title_less_than_3_characters(self):
        """Test form is invalid when title is less than 3 characters"""
        form_data = {'title': 'ab'}
        form = TodoForm(data=form_data)
        
        self.assertFalse(form.is_valid())
        self.assertIn('title', form.errors)
    
    def test_form_invalid_with_whitespace_only_title(self):
        """Test form is invalid when title contains only whitespace"""
        form_data = {'title': '   '}
        form = TodoForm(data=form_data)
        
        self.assertFalse(form.is_valid())
        self.assertIn('title', form.errors)
    
    def test_form_invalid_with_past_due_date_for_new_todo(self):
        """Test form is invalid when due date is in the past for new TODOs"""
        form_data = {
            'title': 'Test TODO',
            'priority': 'MEDIUM',  # Priority is required by form
            'due_date': date.today() - timedelta(days=1)
        }
        form = TodoForm(data=form_data)
        
        self.assertFalse(form.is_valid())
        self.assertIn('due_date', form.errors)
    
    def test_form_valid_with_past_due_date_for_existing_todo(self):
        """Test form is valid with past due date when editing existing TODO"""
        todo = Todo.objects.create(
            title="Existing TODO",
            due_date=date.today() - timedelta(days=1)
        )
        
        form_data = {
            'title': 'Updated TODO',
            'due_date': date.today() - timedelta(days=1),
            'priority': 'MEDIUM'
        }
        form = TodoForm(data=form_data, instance=todo)
        
        self.assertTrue(form.is_valid())
    
    def test_form_description_is_optional(self):
        """Test that description field is optional"""
        form_data = {
            'title': 'Test TODO',
            'description': '',
            'priority': 'MEDIUM'
        }
        form = TodoForm(data=form_data)
        
        self.assertTrue(form.is_valid())
    
    def test_form_due_date_is_optional(self):
        """Test that due_date field is optional"""
        form_data = {
            'title': 'Test TODO',
            'priority': 'MEDIUM'
        }
        form = TodoForm(data=form_data)
        
        self.assertTrue(form.is_valid())
    
    # ------------------------------------------------------------------------
    # 🟡 IMPORTANT: Form Save Behavior
    # ------------------------------------------------------------------------
    
    def test_form_save_creates_new_todo(self):
        """Test form save() creates a new TODO"""
        form_data = {
            'title': 'New TODO',
            'priority': 'HIGH'
        }
        form = TodoForm(data=form_data)
        
        self.assertTrue(form.is_valid())
        todo = form.save()
        
        self.assertEqual(todo.title, 'New TODO')
        self.assertEqual(todo.priority, 'HIGH')
        self.assertIsNotNone(todo.pk)
    
    def test_form_save_updates_existing_todo(self):
        """Test form save() updates existing TODO"""
        todo = Todo.objects.create(title="Original", priority="LOW")
        
        form_data = {
            'title': 'Updated',
            'priority': 'HIGH'
        }
        form = TodoForm(data=form_data, instance=todo)
        
        self.assertTrue(form.is_valid())
        updated_todo = form.save()
        
        self.assertEqual(updated_todo.pk, todo.pk)
        self.assertEqual(updated_todo.title, 'Updated')
        self.assertEqual(updated_todo.priority, 'HIGH')
    
    def test_form_save_sets_completed_at_when_marking_complete(self):
        """Test form save() sets completed_at when marking as completed"""
        todo = Todo.objects.create(title="Test", is_completed=False)
        
        form_data = {
            'title': 'Test',
            'priority': 'MEDIUM',
            'is_completed': True
        }
        form = TodoForm(data=form_data, instance=todo)
        
        self.assertTrue(form.is_valid())
        updated_todo = form.save()
        
        self.assertTrue(updated_todo.is_completed)
        self.assertIsNotNone(updated_todo.completed_at)
    
    def test_form_save_clears_completed_at_when_marking_incomplete(self):
        """Test form save() clears completed_at when marking as incomplete"""
        todo = Todo.objects.create(title="Test", is_completed=True)
        todo.completed_at = timezone.now()
        todo.save()
        
        form_data = {
            'title': 'Test',
            'priority': 'MEDIUM',
            'is_completed': False
        }
        form = TodoForm(data=form_data, instance=todo)
        
        self.assertTrue(form.is_valid())
        updated_todo = form.save()
        
        self.assertFalse(updated_todo.is_completed)
        self.assertIsNone(updated_todo.completed_at)
    
    def test_form_save_with_commit_false(self):
        """Test form save(commit=False) doesn't save to database"""
        form_data = {
            'title': 'Test TODO',
            'priority': 'MEDIUM'
        }
        form = TodoForm(data=form_data)
        
        self.assertTrue(form.is_valid())
        todo = form.save(commit=False)
        
        self.assertIsNone(todo.pk)  # Not saved to database yet
        self.assertEqual(todo.title, 'Test TODO')


class TodoFilterFormTests(TestCase):
    """Test suite for TodoFilterForm"""
    
    def test_all_fields_are_optional(self):
        """Test that all filter form fields are optional"""
        form = TodoFilterForm(data={})
        
        self.assertTrue(form.is_valid())
    
    def test_form_with_all_fields(self):
        """Test form with all fields populated"""
        form_data = {
            'status': 'pending',
            'priority': 'HIGH',
            'search': 'test',
            'sort': '-created_at'
        }
        form = TodoFilterForm(data=form_data)
        
        self.assertTrue(form.is_valid())


# ============================================================================
# SECTION 3: VIEW TESTS
# ============================================================================
# Tests for all view functions including:
# - todo_list (filtering, sorting, search, stats)
# - todo_create
# - todo_edit
# - todo_delete
# - todo_toggle
# - todo_detail
# ============================================================================

class TodoListViewTests(TestCase):
    """Test suite for todo_list view"""
    
    def setUp(self):
        """Set up test client and sample TODOs"""
        self.client = Client()
        self.url = reverse('todos:todo_list')
        
        # Create sample TODOs
        self.todo1 = Todo.objects.create(
            title="Pending High Priority",
            priority="HIGH",
            is_completed=False,
            due_date=date.today() + timedelta(days=7)
        )
        self.todo2 = Todo.objects.create(
            title="Completed Medium Priority",
            priority="MEDIUM",
            is_completed=True
        )
        self.todo3 = Todo.objects.create(
            title="Overdue Low Priority",
            priority="LOW",
            is_completed=False,
            due_date=date.today() - timedelta(days=1)
        )
    
    # ------------------------------------------------------------------------
    # 🔴 CRITICAL: Basic View Functionality
    # ------------------------------------------------------------------------
    
    def test_view_returns_200_status(self):
        """Test that todo_list view returns 200 status code"""
        response = self.client.get(self.url)
        
        self.assertEqual(response.status_code, 200)
    
    def test_view_uses_correct_template(self):
        """Test that todo_list view uses home.html template"""
        response = self.client.get(self.url)
        
        self.assertTemplateUsed(response, 'home.html')
    
    def test_view_context_contains_todos(self):
        """Test that view context contains todos"""
        response = self.client.get(self.url)
        
        self.assertIn('todos', response.context)
        self.assertEqual(len(response.context['todos']), 3)
    
    def test_view_context_contains_stats(self):
        """Test that view context contains statistics"""
        response = self.client.get(self.url)
        
        self.assertIn('stats', response.context)
        stats = response.context['stats']
        
        self.assertEqual(stats['total'], 3)
        self.assertEqual(stats['completed'], 1)
        self.assertEqual(stats['pending'], 2)
        self.assertEqual(stats['overdue'], 1)
    
    # ------------------------------------------------------------------------
    # 🔴 CRITICAL: Filtering Functionality
    # ------------------------------------------------------------------------
    
    def test_filter_by_status_pending(self):
        """Test filtering TODOs by pending status"""
        response = self.client.get(self.url, {'status': 'pending'})
        todos = response.context['todos']
        
        self.assertEqual(len(todos), 2)
        for todo in todos:
            self.assertFalse(todo.is_completed)
    
    def test_filter_by_status_completed(self):
        """Test filtering TODOs by completed status"""
        response = self.client.get(self.url, {'status': 'completed'})
        todos = response.context['todos']
        
        self.assertEqual(len(todos), 1)
        self.assertTrue(todos[0].is_completed)
    
    def test_filter_by_status_overdue(self):
        """Test filtering TODOs by overdue status"""
        response = self.client.get(self.url, {'status': 'overdue'})
        todos = response.context['todos']
        
        self.assertEqual(len(todos), 1)
        self.assertTrue(todos[0].is_overdue)
    
    def test_filter_by_priority_high(self):
        """Test filtering TODOs by HIGH priority"""
        response = self.client.get(self.url, {'priority': 'high'})
        todos = response.context['todos']
        
        self.assertEqual(len(todos), 1)
        self.assertEqual(todos[0].priority, 'HIGH')
    
    def test_filter_by_priority_medium(self):
        """Test filtering TODOs by MEDIUM priority"""
        response = self.client.get(self.url, {'priority': 'medium'})
        todos = response.context['todos']
        
        self.assertEqual(len(todos), 1)
        self.assertEqual(todos[0].priority, 'MEDIUM')
    
    def test_filter_by_priority_low(self):
        """Test filtering TODOs by LOW priority"""
        response = self.client.get(self.url, {'priority': 'low'})
        todos = response.context['todos']
        
        self.assertEqual(len(todos), 1)
        self.assertEqual(todos[0].priority, 'LOW')
    
    # ------------------------------------------------------------------------
    # 🟡 IMPORTANT: Search Functionality
    # ------------------------------------------------------------------------
    
    def test_search_by_title(self):
        """Test searching TODOs by title"""
        response = self.client.get(self.url, {'search': 'Pending'})
        todos = response.context['todos']
        
        self.assertEqual(len(todos), 1)
        self.assertIn('Pending', todos[0].title)
    
    def test_search_by_description(self):
        """Test searching TODOs by description"""
        todo = Todo.objects.create(
            title="Test",
            description="Special keyword here"
        )
        
        response = self.client.get(self.url, {'search': 'Special keyword'})
        todos = response.context['todos']
        
        self.assertIn(todo, todos)
    
    def test_search_case_insensitive(self):
        """Test that search is case insensitive"""
        response = self.client.get(self.url, {'search': 'PENDING'})
        todos = response.context['todos']
        
        self.assertGreater(len(todos), 0)
    
    # ------------------------------------------------------------------------
    # 🟡 IMPORTANT: Sorting Functionality
    # ------------------------------------------------------------------------
    
    def test_sort_by_created_at_newest_first(self):
        """Test sorting by creation date (newest first)"""
        response = self.client.get(self.url, {'sort': '-created_at'})
        todos = list(response.context['todos'])
        
        # Check that todos are in descending order by created_at
        for i in range(len(todos) - 1):
            self.assertGreaterEqual(todos[i].created_at, todos[i + 1].created_at)
    
    def test_sort_by_priority(self):
        """Test sorting by priority"""
        response = self.client.get(self.url, {'sort': 'priority'})
        todos = list(response.context['todos'])
        
        # Verify we got results
        self.assertGreater(len(todos), 0)
    
    def test_sort_by_title(self):
        """Test sorting by title alphabetically"""
        response = self.client.get(self.url, {'sort': 'title'})
        todos = list(response.context['todos'])
        
        # Check that titles are in alphabetical order
        titles = [todo.title for todo in todos]
        self.assertEqual(titles, sorted(titles))
    
    # ------------------------------------------------------------------------
    # 🟡 IMPORTANT: Multiple Filters Combined
    # ------------------------------------------------------------------------
    
    def test_multiple_filters_combined(self):
        """Test using multiple filters together"""
        response = self.client.get(self.url, {
            'status': 'pending',
            'priority': 'high',
            'sort': 'title'
        })
        todos = response.context['todos']
        
        self.assertEqual(len(todos), 1)
        self.assertEqual(todos[0].priority, 'HIGH')
        self.assertFalse(todos[0].is_completed)
    
    def test_empty_list_with_no_matches(self):
        """Test that empty list is returned when no TODOs match filters"""
        response = self.client.get(self.url, {
            'status': 'completed',
            'priority': 'high'
        })
        todos = response.context['todos']
        
        self.assertEqual(len(todos), 0)


class TodoCreateViewTests(TestCase):
    """Test suite for todo_create view"""
    
    def setUp(self):
        """Set up test client and URL"""
        self.client = Client()
        self.url = reverse('todos:todo_create')
    
    # ------------------------------------------------------------------------
    # 🔴 CRITICAL: GET Request
    # ------------------------------------------------------------------------
    
    def test_get_returns_200_and_shows_form(self):
        """Test GET request returns 200 and displays form"""
        response = self.client.get(self.url)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('form', response.context)
        self.assertIsInstance(response.context['form'], TodoForm)
    
    # ------------------------------------------------------------------------
    # 🔴 CRITICAL: POST Request with Valid Data
    # ------------------------------------------------------------------------
    
    def test_post_with_valid_data_creates_todo(self):
        """Test POST with valid data creates a new TODO"""
        initial_count = Todo.objects.count()
        
        form_data = {
            'title': 'New TODO',
            'description': 'Test Description',
            'priority': 'HIGH'
        }
        response = self.client.post(self.url, data=form_data)
        
        self.assertEqual(Todo.objects.count(), initial_count + 1)
        
        todo = Todo.objects.latest('created_at')
        self.assertEqual(todo.title, 'New TODO')
        self.assertEqual(todo.description, 'Test Description')
        self.assertEqual(todo.priority, 'HIGH')
    
    def test_post_with_valid_data_redirects_to_list(self):
        """Test POST with valid data redirects to todo list"""
        form_data = {
            'title': 'New TODO',
            'priority': 'MEDIUM'
        }
        response = self.client.post(self.url, data=form_data)
        
        self.assertRedirects(response, reverse('todos:todo_list'))
    
    def test_post_with_valid_data_shows_success_message(self):
        """Test POST with valid data displays success message"""
        form_data = {
            'title': 'New TODO',
            'priority': 'MEDIUM'
        }
        response = self.client.post(self.url, data=form_data, follow=True)
        
        messages = list(response.context['messages'])
        self.assertEqual(len(messages), 1)
        self.assertIn('created successfully', str(messages[0]))
    
    # ------------------------------------------------------------------------
    # 🔴 CRITICAL: POST Request with Invalid Data
    # ------------------------------------------------------------------------
    
    def test_post_without_title_shows_error(self):
        """Test POST without title shows validation error"""
        form_data = {'description': 'Test'}
        response = self.client.post(self.url, data=form_data)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('form', response.context)
        self.assertFalse(response.context['form'].is_valid())
    
    def test_post_with_short_title_shows_error(self):
        """Test POST with title too short shows validation error"""
        form_data = {'title': 'ab'}
        response = self.client.post(self.url, data=form_data, follow=True)
        
        # Should show error message
        messages = list(response.context['messages'])
        self.assertGreater(len(messages), 0)


class TodoEditViewTests(TestCase):
    """Test suite for todo_edit view"""
    
    def setUp(self):
        """Set up test client and sample TODO"""
        self.client = Client()
        self.todo = Todo.objects.create(
            title="Original Title",
            priority="MEDIUM",
            is_completed=False
        )
        self.url = reverse('todos:todo_edit', args=[self.todo.pk])
    
    # ------------------------------------------------------------------------
    # 🔴 CRITICAL: GET Request
    # ------------------------------------------------------------------------
    
    def test_get_with_valid_pk_returns_200(self):
        """Test GET with valid pk returns 200"""
        response = self.client.get(self.url)
        
        self.assertEqual(response.status_code, 200)
    
    def test_get_with_invalid_pk_returns_404(self):
        """Test GET with invalid pk returns 404"""
        url = reverse('todos:todo_edit', args=[99999])
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, 404)
    
    def test_get_shows_form_prepopulated_with_todo_data(self):
        """Test GET displays form pre-populated with existing TODO data"""
        response = self.client.get(self.url)
        
        self.assertIn('form', response.context)
        form = response.context['form']
        self.assertEqual(form.instance, self.todo)
        self.assertEqual(form.initial['title'], self.todo.title)
    
    # ------------------------------------------------------------------------
    # 🔴 CRITICAL: POST Request
    # ------------------------------------------------------------------------
    
    def test_post_with_valid_data_updates_todo(self):
        """Test POST with valid data updates the TODO"""
        form_data = {
            'title': 'Updated Title',
            'priority': 'HIGH'
        }
        response = self.client.post(self.url, data=form_data)
        
        self.todo.refresh_from_db()
        self.assertEqual(self.todo.title, 'Updated Title')
        self.assertEqual(self.todo.priority, 'HIGH')
    
    def test_post_with_valid_data_redirects_to_list(self):
        """Test POST with valid data redirects to list"""
        form_data = {
            'title': 'Updated',
            'priority': 'MEDIUM'
        }
        response = self.client.post(self.url, data=form_data)
        
        self.assertRedirects(response, reverse('todos:todo_list'))
    
    def test_post_with_valid_data_shows_success_message(self):
        """Test POST with valid data shows success message"""
        form_data = {
            'title': 'Updated',
            'priority': 'MEDIUM'
        }
        response = self.client.post(self.url, data=form_data, follow=True)
        
        messages = list(response.context['messages'])
        self.assertEqual(len(messages), 1)
        self.assertIn('updated successfully', str(messages[0]))
    
    def test_marking_as_completed_sets_completed_at(self):
        """Test marking TODO as completed sets completed_at timestamp"""
        form_data = {
            'title': self.todo.title,
            'priority': self.todo.priority,
            'is_completed': True
        }
        response = self.client.post(self.url, data=form_data)
        
        self.todo.refresh_from_db()
        self.assertTrue(self.todo.is_completed)
        self.assertIsNotNone(self.todo.completed_at)
    
    def test_marking_as_incomplete_clears_completed_at(self):
        """Test marking TODO as incomplete clears completed_at"""
        self.todo.mark_completed()
        self.todo.save()
        
        form_data = {
            'title': self.todo.title,
            'priority': self.todo.priority,
            'is_completed': False
        }
        response = self.client.post(self.url, data=form_data)
        
        self.todo.refresh_from_db()
        self.assertFalse(self.todo.is_completed)
        self.assertIsNone(self.todo.completed_at)


class TodoDeleteViewTests(TestCase):
    """Test suite for todo_delete view"""
    
    def setUp(self):
        """Set up test client and sample TODO"""
        self.client = Client()
        self.todo = Todo.objects.create(title="To Be Deleted")
        self.url = reverse('todos:todo_delete', args=[self.todo.pk])
    
    # ------------------------------------------------------------------------
    # 🔴 CRITICAL: GET Request (Confirmation Page)
    # ------------------------------------------------------------------------
    
    def test_get_with_valid_pk_returns_200(self):
        """Test GET with valid pk returns 200 (confirmation page)"""
        response = self.client.get(self.url)
        
        self.assertEqual(response.status_code, 200)
    
    def test_get_with_invalid_pk_returns_404(self):
        """Test GET with invalid pk returns 404"""
        url = reverse('todos:todo_delete', args=[99999])
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, 404)
    
    def test_get_shows_confirmation_page_with_todo(self):
        """Test GET displays confirmation page with TODO details"""
        response = self.client.get(self.url)
        
        self.assertIn('todo', response.context)
        self.assertEqual(response.context['todo'], self.todo)
    
    # ------------------------------------------------------------------------
    # 🔴 CRITICAL: POST Request (Delete Action)
    # ------------------------------------------------------------------------
    
    def test_post_with_valid_pk_deletes_todo(self):
        """Test POST with valid pk deletes the TODO"""
        todo_id = self.todo.pk
        initial_count = Todo.objects.count()
        
        response = self.client.post(self.url)
        
        self.assertEqual(Todo.objects.count(), initial_count - 1)
        with self.assertRaises(Todo.DoesNotExist):
            Todo.objects.get(pk=todo_id)
    
    def test_post_with_valid_pk_redirects_to_list(self):
        """Test POST with valid pk redirects to list"""
        response = self.client.post(self.url)
        
        self.assertRedirects(response, reverse('todos:todo_list'))
    
    def test_post_with_valid_pk_shows_success_message(self):
        """Test POST with valid pk shows success message"""
        response = self.client.post(self.url, follow=True)
        
        messages = list(response.context['messages'])
        self.assertEqual(len(messages), 1)
        self.assertIn('deleted successfully', str(messages[0]))
    
    def test_post_with_invalid_pk_returns_404(self):
        """Test POST with invalid pk returns 404"""
        url = reverse('todos:todo_delete', args=[99999])
        response = self.client.post(url)
        
        self.assertEqual(response.status_code, 404)


class TodoToggleViewTests(TestCase):
    """Test suite for todo_toggle view"""
    
    def setUp(self):
        """Set up test client and sample TODO"""
        self.client = Client()
        self.todo = Todo.objects.create(
            title="Toggle Test",
            is_completed=False
        )
        self.url = reverse('todos:todo_toggle', args=[self.todo.pk])
    
    # ------------------------------------------------------------------------
    # 🔴 CRITICAL: Toggle Completion Status
    # ------------------------------------------------------------------------
    
    def test_post_toggles_incomplete_to_complete(self):
        """Test POST toggles TODO from incomplete to complete"""
        self.assertFalse(self.todo.is_completed)
        
        response = self.client.post(self.url)
        
        self.todo.refresh_from_db()
        self.assertTrue(self.todo.is_completed)
    
    def test_post_toggles_complete_to_incomplete(self):
        """Test POST toggles TODO from complete to incomplete"""
        self.todo.mark_completed()
        self.todo.save()
        self.assertTrue(self.todo.is_completed)
        
        response = self.client.post(self.url)
        
        self.todo.refresh_from_db()
        self.assertFalse(self.todo.is_completed)
    
    def test_post_sets_completed_at_when_marking_complete(self):
        """Test POST sets completed_at timestamp when marking complete"""
        response = self.client.post(self.url)
        
        self.todo.refresh_from_db()
        self.assertIsNotNone(self.todo.completed_at)
    
    def test_post_clears_completed_at_when_marking_incomplete(self):
        """Test POST clears completed_at when marking incomplete"""
        self.todo.mark_completed()
        self.todo.save()
        
        response = self.client.post(self.url)
        
        self.todo.refresh_from_db()
        self.assertIsNone(self.todo.completed_at)
    
    # ------------------------------------------------------------------------
    # 🟡 IMPORTANT: Non-AJAX Request Behavior
    # ------------------------------------------------------------------------
    
    def test_post_redirects_to_list_for_non_ajax(self):
        """Test POST redirects to list for non-AJAX requests"""
        response = self.client.post(self.url)
        
        self.assertRedirects(response, reverse('todos:todo_list'))
    
    # ------------------------------------------------------------------------
    # 🟡 IMPORTANT: AJAX Request Behavior
    # ------------------------------------------------------------------------
    
    def test_post_returns_json_for_ajax_request(self):
        """Test POST returns JSON response for AJAX requests"""
        response = self.client.post(
            self.url,
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        
        self.assertEqual(response['Content-Type'], 'application/json')
        data = json.loads(response.content)
        self.assertTrue(data['success'])
        self.assertIn('status', data)
        self.assertIn('is_completed', data)
    
    # ------------------------------------------------------------------------
    # 🔴 CRITICAL: Error Handling
    # ------------------------------------------------------------------------
    
    def test_get_request_is_rejected(self):
        """Test GET request returns 405 Method Not Allowed"""
        response = self.client.get(self.url)
        
        self.assertEqual(response.status_code, 405)
    
    def test_invalid_pk_returns_404(self):
        """Test POST with invalid pk returns 404"""
        url = reverse('todos:todo_toggle', args=[99999])
        response = self.client.post(url)
        
        self.assertEqual(response.status_code, 404)


class TodoDetailViewTests(TestCase):
    """Test suite for todo_detail view"""
    
    def setUp(self):
        """Set up test client and sample TODO"""
        self.client = Client()
        self.todo = Todo.objects.create(
            title="Detail Test",
            description="Test Description",
            priority="HIGH"
        )
        self.url = reverse('todos:todo_detail', args=[self.todo.pk])
    
    # ------------------------------------------------------------------------
    # 🔴 CRITICAL: Basic Functionality
    # ------------------------------------------------------------------------
    
    def test_get_with_valid_pk_returns_200(self):
        """Test GET with valid pk returns 200"""
        response = self.client.get(self.url)
        
        self.assertEqual(response.status_code, 200)
    
    def test_get_with_invalid_pk_returns_404(self):
        """Test GET with invalid pk returns 404"""
        url = reverse('todos:todo_detail', args=[99999])
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, 404)
    
    def test_context_contains_correct_todo(self):
        """Test context contains the correct TODO"""
        response = self.client.get(self.url)
        
        self.assertIn('todo', response.context)
        self.assertEqual(response.context['todo'], self.todo)


# ============================================================================
# SECTION 4: URL TESTS
# ============================================================================
# Tests for URL routing and reverse lookups
# ============================================================================

class URLTests(TestCase):
    """Test suite for URL routing"""
    
    def setUp(self):
        """Set up sample TODO for URL tests"""
        self.todo = Todo.objects.create(title="URL Test")
    
    # ------------------------------------------------------------------------
    # 🔴 CRITICAL: URL Resolution
    # ------------------------------------------------------------------------
    
    def test_root_url_resolves_to_todo_list(self):
        """Test root URL resolves to todo_list view"""
        url = reverse('todos:todo_list')
        self.assertEqual(resolve(url).func, todo_list)
    
    def test_create_url_resolves_to_todo_create(self):
        """Test create URL resolves to todo_create view"""
        url = reverse('todos:todo_create')
        self.assertEqual(resolve(url).func, todo_create)
    
    def test_detail_url_resolves_to_todo_detail(self):
        """Test detail URL resolves to todo_detail view"""
        url = reverse('todos:todo_detail', args=[self.todo.pk])
        self.assertEqual(resolve(url).func, todo_detail)
    
    def test_edit_url_resolves_to_todo_edit(self):
        """Test edit URL resolves to todo_edit view"""
        url = reverse('todos:todo_edit', args=[self.todo.pk])
        self.assertEqual(resolve(url).func, todo_edit)
    
    def test_delete_url_resolves_to_todo_delete(self):
        """Test delete URL resolves to todo_delete view"""
        url = reverse('todos:todo_delete', args=[self.todo.pk])
        self.assertEqual(resolve(url).func, todo_delete)
    
    def test_toggle_url_resolves_to_todo_toggle(self):
        """Test toggle URL resolves to todo_toggle view"""
        url = reverse('todos:todo_toggle', args=[self.todo.pk])
        self.assertEqual(resolve(url).func, todo_toggle)
    
    # ------------------------------------------------------------------------
    # 🟡 IMPORTANT: Reverse URL Lookups
    # ------------------------------------------------------------------------
    
    def test_reverse_url_names_work_correctly(self):
        """Test that all URL names work with reverse lookup"""
        urls = [
            ('todos:todo_list', [], '/'),
            ('todos:todo_create', [], '/create/'),
            ('todos:todo_detail', [1], '/1/'),
            ('todos:todo_edit', [1], '/1/edit/'),
            ('todos:todo_delete', [1], '/1/delete/'),
            ('todos:todo_toggle', [1], '/1/toggle/'),
        ]
        
        for name, args, expected_path in urls:
            url = reverse(name, args=args)
            self.assertEqual(url, expected_path)


# ============================================================================
# SECTION 5: ADMIN TESTS
# ============================================================================
# Tests for admin interface configuration
# ============================================================================

class TodoAdminTests(TestCase):
    """Test suite for Todo admin interface"""
    
    def setUp(self):
        """Set up admin site and sample TODO"""
        self.site = AdminSite()
        self.admin = TodoAdmin(Todo, self.site)
        self.todo = Todo.objects.create(
            title="Admin Test",
            priority="HIGH",
            is_completed=False
        )
    
    # ------------------------------------------------------------------------
    # 🟡 IMPORTANT: Admin Configuration
    # ------------------------------------------------------------------------
    
    def test_todo_model_is_registered_in_admin(self):
        """Test that Todo model is registered in admin"""
        from django.contrib import admin
        self.assertIn(Todo, admin.site._registry)
    
    def test_list_display_fields(self):
        """Test list_display configuration"""
        expected_fields = ['title', 'priority_badge', 'due_date', 'status_badge', 'created_at']
        self.assertEqual(list(self.admin.list_display), expected_fields)
    
    def test_list_filter_fields(self):
        """Test list_filter configuration"""
        self.assertIn('is_completed', self.admin.list_filter)
        self.assertIn('priority', self.admin.list_filter)
    
    def test_search_fields(self):
        """Test search_fields configuration"""
        self.assertIn('title', self.admin.search_fields)
        self.assertIn('description', self.admin.search_fields)
    
    def test_readonly_fields(self):
        """Test readonly_fields configuration"""
        self.assertIn('created_at', self.admin.readonly_fields)
        self.assertIn('updated_at', self.admin.readonly_fields)
        self.assertIn('completed_at', self.admin.readonly_fields)


# ============================================================================
# SECTION 6: INTEGRATION TESTS
# ============================================================================
# Tests for end-to-end workflows and complex interactions
# ============================================================================

class IntegrationTests(TestCase):
    """Test suite for end-to-end workflows"""
    
    def setUp(self):
        """Set up test client"""
        self.client = Client()
    
    # ------------------------------------------------------------------------
    # 🔴 CRITICAL: Complete Workflows
    # ------------------------------------------------------------------------
    
    def test_complete_todo_lifecycle(self):
        """Test complete TODO lifecycle: create → edit → complete → delete"""
        # 1. Create TODO
        create_url = reverse('todos:todo_create')
        form_data = {
            'title': 'Lifecycle Test',
            'description': 'Test Description',
            'priority': 'HIGH'
        }
        response = self.client.post(create_url, data=form_data)
        self.assertEqual(response.status_code, 302)
        
        todo = Todo.objects.get(title='Lifecycle Test')
        self.assertIsNotNone(todo)
        
        # 2. Edit TODO
        edit_url = reverse('todos:todo_edit', args=[todo.pk])
        form_data['title'] = 'Updated Lifecycle Test'
        response = self.client.post(edit_url, data=form_data)
        self.assertEqual(response.status_code, 302)
        
        todo.refresh_from_db()
        self.assertEqual(todo.title, 'Updated Lifecycle Test')
        
        # 3. Mark as complete
        toggle_url = reverse('todos:todo_toggle', args=[todo.pk])
        response = self.client.post(toggle_url)
        
        todo.refresh_from_db()
        self.assertTrue(todo.is_completed)
        
        # 4. Delete TODO
        delete_url = reverse('todos:todo_delete', args=[todo.pk])
        response = self.client.post(delete_url)
        
        with self.assertRaises(Todo.DoesNotExist):
            Todo.objects.get(pk=todo.pk)
    
    def test_overdue_detection_workflow(self):
        """Test overdue detection: create with due date → check overdue → complete"""
        # Create TODO with past due date
        todo = Todo.objects.create(
            title="Overdue Test",
            due_date=date.today() - timedelta(days=1),
            is_completed=False
        )
        
        # Check it's marked as overdue
        self.assertTrue(todo.is_overdue)
        
        # Complete the TODO
        todo.mark_completed()
        
        # Should no longer be overdue
        self.assertFalse(todo.is_overdue)
    
    def test_filter_and_search_combination(self):
        """Test using filters and search together"""
        # Create diverse set of TODOs
        Todo.objects.create(title="High Priority Task", priority="HIGH", is_completed=False)
        Todo.objects.create(title="Low Priority Task", priority="LOW", is_completed=True)
        Todo.objects.create(title="Another Task", priority="HIGH", is_completed=True)
        
        # Filter by HIGH priority AND completed status
        list_url = reverse('todos:todo_list')
        response = self.client.get(list_url, {
            'priority': 'high',
            'status': 'completed'
        })
        
        todos = response.context['todos']
        self.assertEqual(len(todos), 1)
        self.assertEqual(todos[0].title, "Another Task")
    
    # ------------------------------------------------------------------------
    # 🟡 IMPORTANT: Statistics Accuracy
    # ------------------------------------------------------------------------
    
    def test_statistics_update_after_creating_todo(self):
        """Test statistics update correctly after creating a TODO"""
        list_url = reverse('todos:todo_list')
        
        # Get initial stats
        response = self.client.get(list_url)
        initial_total = response.context['stats']['total']
        
        # Create a TODO
        Todo.objects.create(title="Stats Test")
        
        # Check stats updated
        response = self.client.get(list_url)
        new_total = response.context['stats']['total']
        self.assertEqual(new_total, initial_total + 1)
    
    def test_statistics_update_after_completing_todo(self):
        """Test statistics update after completing a TODO"""
        todo = Todo.objects.create(title="Complete Stats Test", is_completed=False)
        
        list_url = reverse('todos:todo_list')
        
        # Get initial stats
        response = self.client.get(list_url)
        initial_completed = response.context['stats']['completed']
        initial_pending = response.context['stats']['pending']
        
        # Complete the TODO
        todo.mark_completed()
        
        # Check stats updated
        response = self.client.get(list_url)
        new_completed = response.context['stats']['completed']
        new_pending = response.context['stats']['pending']
        
        self.assertEqual(new_completed, initial_completed + 1)
        self.assertEqual(new_pending, initial_pending - 1)
    
    def test_statistics_update_after_deleting_todo(self):
        """Test statistics update after deleting a TODO"""
        todo = Todo.objects.create(title="Delete Stats Test")
        
        list_url = reverse('todos:todo_list')
        
        # Get initial stats
        response = self.client.get(list_url)
        initial_total = response.context['stats']['total']
        
        # Delete the TODO
        todo.delete()
        
        # Check stats updated
        response = self.client.get(list_url)
        new_total = response.context['stats']['total']
        
        self.assertEqual(new_total, initial_total - 1)
    
    # ------------------------------------------------------------------------
    # 🟢 NICE TO HAVE: Edge Cases
    # ------------------------------------------------------------------------
    
    def test_todo_with_maximum_title_length(self):
        """Test creating TODO with exactly 200 character title"""
        title = "x" * 200
        todo = Todo.objects.create(title=title)
        
        self.assertEqual(len(todo.title), 200)
    
    def test_todo_with_very_long_description(self):
        """Test creating TODO with very long description"""
        description = "x" * 10000
        todo = Todo.objects.create(
            title="Long Description Test",
            description=description
        )
        
        self.assertEqual(len(todo.description), 10000)
    
    def test_todo_with_special_characters(self):
        """Test creating TODO with special characters in title"""
        special_title = "TODO: Test @#$%^&*() <script>alert('xss')</script>"
        todo = Todo.objects.create(title=special_title)
        
        self.assertEqual(todo.title, special_title)
    
    def test_multiple_toggles_in_sequence(self):
        """Test toggling completion status multiple times"""
        todo = Todo.objects.create(title="Toggle Test", is_completed=False)
        
        # Toggle 5 times
        for i in range(5):
            todo.mark_completed() if not todo.is_completed else todo.mark_incomplete()
        
        # Should end up as completed (started False, toggled odd number of times)
        self.assertTrue(todo.is_completed)
    
    def test_empty_database_displays_correctly(self):
        """Test that empty TODO list displays without errors"""
        # Make sure database is empty
        Todo.objects.all().delete()
        
        list_url = reverse('todos:todo_list')
        response = self.client.get(list_url)
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['todos']), 0)
        self.assertEqual(response.context['stats']['total'], 0)


# ============================================================================
# TEST EXECUTION SUMMARY
# ============================================================================
# 
# To run all tests:
#   uv run python manage.py test todos
# 
# To run specific test class:
#   uv run python manage.py test todos.tests.TodoModelTests
# 
# To run specific test method:
#   uv run python manage.py test todos.tests.TodoModelTests.test_create_todo_with_all_fields
# 
# To run with verbose output:
#   uv run python manage.py test todos --verbosity=2
# 
# To run with coverage (if coverage.py is installed):
#   coverage run --source='.' manage.py test todos
#   coverage report
# 
# ============================================================================
