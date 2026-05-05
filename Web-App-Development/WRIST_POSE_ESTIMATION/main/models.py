from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinLengthValidator, MaxLengthValidator
from django.core.exceptions import ValidationError

def validate_phone_prefix(value):
    if not value.startswith(('05', '06', '07')):
        raise ValidationError("رقم الهاتف يجب أن يبدأ بـ 05 أو 06 أو 07.")

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(upload_to='avatars', null=True, blank=True)
    phone_number = models.CharField(max_length=10, validators=[MinLengthValidator(10), MaxLengthValidator(10), validate_phone_prefix], unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f'Profile --> {self.user.username}'
    
class Subscription(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='subscription')
    start_at = models.DateTimeField(auto_now_add=True)
    end_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f'{self.user.username} Subscription'