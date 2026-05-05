from .models import Subscription, User
from datetime import timedelta
from django.utils import timezone
from django.dispatch import receiver
from django.db.models.signals import post_save, pre_delete
from django.conf import settings
import os

@receiver(post_save, sender=Subscription)
def set_subscription_end(sender, instance, created, **kwargs):
    if created and not instance.end_at:
        instance.end_at = instance.start_at + timedelta(days=30)
        instance.save()
        
@receiver(pre_delete, sender=User)
def delete_user_profile_and_subscription(sender, instance, **kwargs):
    if instance.profile:
        if instance.profile.avatar:
            if os.path.exists(instance.profile.avatar.path):
                os.remove(instance.profile.avatar.path)
        instance.profile.delete()
    if instance.subscription:
        instance.subscription.delete()

