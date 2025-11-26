from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from django.db.models import Q
from datetime import date

from .models import Todo
from .forms import TodoForm, TodoFilterForm


def todo_list(request):
    """
    Display a list of all TODOs with filtering and sorting options.
    """
    todos = Todo.objects.all()
    
    # Get filter parameters
    filter_status = request.GET.get('status', 'all')
    filter_priority = request.GET.get('priority', 'all')
    search_query = request.GET.get('search', '')
    sort_by = request.GET.get('sort', '-created_at')
    
    # Apply status filter
    if filter_status == 'completed':
        todos = todos.filter(is_completed=True)
    elif filter_status == 'pending':
        todos = todos.filter(is_completed=False)
    elif filter_status == 'overdue':
        todos = todos.filter(
            is_completed=False,
            due_date__lt=date.today()
        )
    
    # Apply priority filter
    if filter_priority != 'all':
        todos = todos.filter(priority=filter_priority.upper())
    
    # Apply search filter
    if search_query:
        todos = todos.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    # Apply sorting
    valid_sort_fields = [
        'created_at', '-created_at',
        'due_date', '-due_date',
        'priority', '-priority',
        'title', '-title',
        'is_completed', '-is_completed'
    ]
    if sort_by in valid_sort_fields:
        todos = todos.order_by(sort_by)
    
    # Calculate statistics
    stats = {
        'total': Todo.objects.count(),
        'completed': Todo.objects.filter(is_completed=True).count(),
        'pending': Todo.objects.filter(is_completed=False).count(),
        'overdue': Todo.objects.filter(
            is_completed=False,
            due_date__lt=date.today()
        ).count(),
    }
    
    context = {
        'todos': todos,
        'stats': stats,
        'filter_status': filter_status,
        'filter_priority': filter_priority,
        'search_query': search_query,
        'sort_by': sort_by,
    }
    
    return render(request, 'home.html', context)


def todo_create(request):
    """
    Create a new TODO item.
    """
    if request.method == 'POST':
        form = TodoForm(request.POST)
        if form.is_valid():
            try:
                todo = form.save()
                messages.success(request, f'TODO "{todo.title}" created successfully!')
                return redirect('todos:todo_list')
            except Exception as e:
                messages.error(request, f'Error creating TODO: {str(e)}')
        else:
            # Form validation failed
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field.title()}: {error}')
    else:
        form = TodoForm()
    
    return render(request, 'todos/todo_form.html', {
        'form': form,
        'is_edit': False,
    })


def todo_edit(request, pk):
    """
    Edit an existing TODO item.
    """
    todo = get_object_or_404(Todo, pk=pk)
    
    if request.method == 'POST':
        form = TodoForm(request.POST, instance=todo)
        if form.is_valid():
            try:
                todo = form.save()
                messages.success(request, f'TODO "{todo.title}" updated successfully!')
                return redirect('todos:todo_list')
            except Exception as e:
                messages.error(request, f'Error updating TODO: {str(e)}')
        else:
            # Form validation failed
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field.title()}: {error}')
    else:
        form = TodoForm(instance=todo)
    
    return render(request, 'todos/todo_form.html', {
        'form': form,
        'todo': todo,
        'is_edit': True,
    })


def todo_delete(request, pk):
    """
    Delete a TODO item.
    """
    todo = get_object_or_404(Todo, pk=pk)
    
    if request.method == 'POST':
        title = todo.title
        try:
            todo.delete()
            messages.success(request, f'TODO "{title}" deleted successfully!')
            return redirect('todos:todo_list')
        except Exception as e:
            messages.error(request, f'Error deleting TODO: {str(e)}')
            return redirect('todos:todo_list')
    
    # GET request - show confirmation page
    return render(request, 'todos/todo_confirm_delete.html', {
        'todo': todo,
    })


@require_http_methods(["POST"])
def todo_toggle(request, pk):
    """
    Toggle the completion status of a TODO item.
    Returns JSON response for AJAX requests.
    """
    todo = get_object_or_404(Todo, pk=pk)
    
    try:
        if todo.is_completed:
            todo.mark_incomplete()
            status = 'incomplete'
            message = f'TODO "{todo.title}" marked as incomplete.'
        else:
            todo.mark_completed()
            status = 'completed'
            message = f'TODO "{todo.title}" marked as completed!'
        
        # Check if it's an AJAX request
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'status': status,
                'is_completed': todo.is_completed,
                'completed_at': todo.completed_at.isoformat() if todo.completed_at else None,
                'message': message,
            })
        else:
            messages.success(request, message)
            return redirect('todos:todo_list')
    
    except Exception as e:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': False,
                'error': str(e),
            }, status=400)
        else:
            messages.error(request, f'Error toggling TODO: {str(e)}')
            return redirect('todos:todo_list')


def todo_detail(request, pk):
    """
    Display detailed view of a single TODO item.
    """
    todo = get_object_or_404(Todo, pk=pk)
    
    context = {
        'todo': todo,
    }
    
    return render(request, 'todos/todo_detail.html', context)
