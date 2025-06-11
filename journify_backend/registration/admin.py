# from django.contrib import admin

# # Register your models here.

# from django.contrib.auth.admin import UserAdmin
# from .models import User

# # Register the User model
# admin.site.register(User, UserAdmin)





from django.contrib.auth.models import Group
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User

class CustomUserAdmin(BaseUserAdmin):
    # Fields to display in the user list
    list_display = ('id', 'username', 'email', 'account_type', 'date_joined')
    
    # Filters for the sidebar
    list_filter = ('account_type', 'is_staff', 'is_superuser', 'is_active')
    
    # Fields in the user detail form
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Account Info', {'fields': ('account_type',)}),
    )

    # Fields in the add user form
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Account Info', {'fields': ('account_type',)}),
    )

# Unregister the original and register the custom one
admin.site.register(User, CustomUserAdmin)





# Unregister Group model
admin.site.unregister(Group)

# Optional: Hide ResetPasswordToken if django_rest_passwordreset is installed
try:
    from django_rest_passwordreset.models import ResetPasswordToken
    admin.site.unregister(ResetPasswordToken)
except:
    pass  # In case the app or model doesn't exist or is already unregistered
