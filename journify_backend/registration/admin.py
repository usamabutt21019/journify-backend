from django.contrib import admin

# Register your models here.

from django.contrib.auth.admin import UserAdmin
from .models import User

# Register the User model
admin.site.register(User, UserAdmin)