from django.contrib import admin
from .models import DiaryEntry

@admin.register(DiaryEntry)
class DiaryEntryAdmin(admin.ModelAdmin):
    # Columns to show in list view
    list_display = ('title', 'get_username', 'date')

    # Filters on the right
    list_filter = ('user', 'date')

    # Search bar
    search_fields = ('title', 'user__username')

    # Read-only fields (non-editable)
    readonly_fields = ('result', 'recommendation')

    # Form fields shown in detail/edit view
    fields = (
        'user',
        'title',
        'content',
        'date',
        'result',
        'recommendation',
    )

    def get_username(self, obj):
        return obj.user.username
    get_username.short_description = 'User'
