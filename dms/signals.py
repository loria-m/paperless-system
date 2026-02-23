from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import CustomUser, Notification
from .tasks import send_email_task

@receiver(post_save, sender=CustomUser)
def handle_user_registration(sender, instance, created, **kwargs):
    if created and instance.role == 'employee':
        admins = CustomUser.objects.filter(role='super_admin')
        for admin in admins:
            Notification.objects.create(user=admin, message=f"New employee pending approval: {instance.username}")
            send_email_task.delay("New Registration Pending", f"User {instance.username} is pending approval.", [admin.email])
    
    elif not created and instance.status == 'approved':
        send_email_task.delay("Account Approved", f"Your account has been approved!\nLogin: http://127.0.0.1:8000", [instance.email])