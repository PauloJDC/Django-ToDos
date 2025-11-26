from django.contrib import admin
from django.utils.html import format_html
from .models import Todo


@admin.register(Todo)
class TodoAdmin(admin.ModelAdmin):
    """
    Admin interface for Todo model.
    """
    list_display = [
        'title',
        'priority_badge',
        'due_date',
        'status_badge',
        'created_at',
    ]
    
    list_filter = [
        'is_completed',
        'priority',
        'due_date',
        'created_at',
    ]
    
    search_fields = [
        'title',
        'description',
    ]
    
    readonly_fields = [
        'created_at',
        'updated_at',
        'completed_at',
    ]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description')
        }),
        ('Schedule', {
            'fields': ('due_date', 'priority')
        }),
        ('Status', {
            'fields': ('is_completed', 'completed_at')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['mark_as_completed', 'mark_as_incomplete']
    
    def priority_badge(self, obj):
        """Display priority with color coding."""
        colors = {
            'LOW': '#28a745',     # green
            'MEDIUM': '#ffc107',  # yellow
            'HIGH': '#dc3545',    # red
        }
        color = colors.get(obj.priority, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px; font-weight: bold;">{}</span>',
            color,
            obj.get_priority_display()
        )
    priority_badge.short_description = 'Priority'
    
    def status_badge(self, obj):
        """Display completion status with color coding."""
        if obj.is_completed:
            return format_html(
                '<span style="background-color: #28a745; color: white; padding: 3px 10px; border-radius: 3px;">✓ Completed</span>'
            )
        elif obj.is_overdue:
            return format_html(
                '<span style="background-color: #dc3545; color: white; padding: 3px 10px; border-radius: 3px;">⚠ Overdue</span>'
            )
        else:
            return format_html(
                '<span style="background-color: #007bff; color: white; padding: 3px 10px; border-radius: 3px;">○ Pending</span>'
            )
    status_badge.short_description = 'Status'
    
    def mark_as_completed(self, request, queryset):
        """Mark selected TODOs as completed."""
        updated = queryset.filter(is_completed=False).count()
        for todo in queryset.filter(is_completed=False):
            todo.mark_completed()
        self.message_user(request, f'{updated} TODO(s) marked as completed.')
    mark_as_completed.short_description = 'Mark selected as completed'
    
    def mark_as_incomplete(self, request, queryset):
        """Mark selected TODOs as incomplete."""
        updated = queryset.filter(is_completed=True).count()
        for todo in queryset.filter(is_completed=True):
            todo.mark_incomplete()
        self.message_user(request, f'{updated} TODO(s) marked as incomplete.')
    mark_as_incomplete.short_description = 'Mark selected as incomplete'
