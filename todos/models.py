from django.db import models
from django.utils import timezone


class Todo(models.Model):
    """
    Model representing a TODO item.
    """
    
    PRIORITY_CHOICES = [
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
    ]
    
    title = models.CharField(
        max_length=200,
        help_text="Title of the TODO item"
    )
    
    description = models.TextField(
        blank=True,
        null=True,
        help_text="Detailed description of the TODO item"
    )
    
    due_date = models.DateField(
        blank=True,
        null=True,
        help_text="Due date for the TODO item"
    )
    
    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_CHOICES,
        default='MEDIUM',
        help_text="Priority level of the TODO item"
    )
    
    is_completed = models.BooleanField(
        default=False,
        help_text="Whether the TODO item has been completed"
    )
    
    completed_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text="Timestamp when the TODO was marked as completed"
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp when the TODO was created"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Timestamp when the TODO was last updated"
    )
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Todo'
        verbose_name_plural = 'Todos'
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_completed']),
            models.Index(fields=['due_date']),
        ]
    
    def __str__(self):
        return self.title
    
    @property
    def is_overdue(self):
        """
        Check if the TODO is overdue.
        Returns True if the TODO has a due date, is not completed, 
        and the due date has passed.
        """
        if self.due_date and not self.is_completed:
            return self.due_date < timezone.now().date()
        return False
    
    def mark_completed(self):
        """
        Mark the TODO as completed and set the completed_at timestamp.
        """
        self.is_completed = True
        self.completed_at = timezone.now()
        self.save()
    
    def mark_incomplete(self):
        """
        Mark the TODO as incomplete and clear the completed_at timestamp.
        """
        self.is_completed = False
        self.completed_at = None
        self.save()
