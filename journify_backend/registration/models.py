from django.db import models

# Create your models here.


from django.contrib.auth.models import AbstractUser,User

class User(AbstractUser):
    ACCOUNT_TYPE_CHOICES = (
        ('free', 'Free'),
        ('premium', 'Premium'),
    )
    email = models.EmailField(unique=True)  # Ensure email is unique
    account_type = models.CharField(
        max_length=10,
        choices=ACCOUNT_TYPE_CHOICES,
        default='free'
    )
    def __str__(self):
        return self.username
    
    
    
# from django.contrib.auth import get_user_model
# User = get_user_model()

class PasswordResetToken(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)  # Uses custom user
    token = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Token for {self.user.email}"