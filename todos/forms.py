"""
Forms for the todos app.
"""
from django import forms
from django.utils import timezone
from .models import Todo


class TodoForm(forms.ModelForm):
    """
    Form for creating and editing TODO items.
    """
    
    class Meta:
        model = Todo
        fields = ['title', 'description', 'due_date', 'priority', 'is_completed']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter TODO title',
                'required': True,
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Enter detailed description (optional)',
                'rows': 4,
            }),
            'due_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'priority': forms.Select(attrs={
                'class': 'form-control',
            }),
            'is_completed': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }
        help_texts = {
            'title': 'Enter a clear, concise title for your TODO',
            'description': 'Add any additional details or context',
            'due_date': 'Set a deadline for this TODO',
            'priority': 'Choose the priority level',
            'is_completed': 'Check to mark this TODO as completed',
        }
    
    def clean_title(self):
        """
        Validate and clean the title field.
        """
        title = self.cleaned_data.get('title', '').strip()
        if not title:
            raise forms.ValidationError('Title is required.')
        if len(title) < 3:
            raise forms.ValidationError('Title must be at least 3 characters long.')
        return title
    
    def clean_due_date(self):
        """
        Validate the due date field.
        """
        due_date = self.cleaned_data.get('due_date')
        if due_date:
            # Check if the due date is not in the past (only for new TODOs)
            if not self.instance.pk and due_date < timezone.now().date():
                raise forms.ValidationError('Due date cannot be in the past.')
        return due_date
    
    def save(self, commit=True):
        """
        Override save to handle completion status changes.
        """
        # Get original completion status from database if editing existing TODO
        if self.instance.pk:
            original_todo = Todo.objects.get(pk=self.instance.pk)
            was_completed = original_todo.is_completed
        else:
            was_completed = False
        
        instance = super().save(commit=False)
        
        # If marking as completed and it wasn't completed before
        if instance.is_completed and not was_completed:
            instance.completed_at = timezone.now()
        # If marking as incomplete and it was completed before
        elif not instance.is_completed and was_completed:
            instance.completed_at = None
        
        if commit:
            instance.save()
        
        return instance


class TodoFilterForm(forms.Form):
    """
    Form for filtering TODOs in the list view.
    """
    
    STATUS_CHOICES = [
        ('all', 'All'),
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('overdue', 'Overdue'),
    ]
    
    SORT_CHOICES = [
        ('-created_at', 'Newest First'),
        ('created_at', 'Oldest First'),
        ('due_date', 'Due Date (Earliest First)'),
        ('-due_date', 'Due Date (Latest First)'),
        ('priority', 'Priority (Low to High)'),
        ('-priority', 'Priority (High to Low)'),
        ('title', 'Title (A-Z)'),
        ('-title', 'Title (Z-A)'),
    ]
    
    status = forms.ChoiceField(
        choices=STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control form-control-sm'})
    )
    
    priority = forms.ChoiceField(
        choices=[('all', 'All Priorities')] + list(Todo.PRIORITY_CHOICES),
        required=False,
        widget=forms.Select(attrs={'class': 'form-control form-control-sm'})
    )
    
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-sm',
            'placeholder': 'Search TODOs...',
        })
    )
    
    sort = forms.ChoiceField(
        choices=SORT_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control form-control-sm'})
    )

