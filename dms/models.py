from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('super_admin', 'Super Admin'),
        ('governor', 'Governor'),
        ('dept_head', 'Department Head'),
        ('executive', 'Executive'),
        ('employee', 'Employee'),
    )
    STATUS_CHOICES = (('pending', 'Pending'), ('approved', 'Approved'), ('rejected', 'Rejected'))
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='employee')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    department = models.ForeignKey('Department', null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

class Department(models.Model):
    name = models.CharField(max_length=150, unique=True)
    head = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='dept_head')

class Document(models.Model):
    STATUS_CHOICES = (('draft','Draft'),('sent','Sent'),('under_review','Under Review'),('approved','Approved'),('rejected','Rejected'),('e_signed','E-Signed'),('archived','Archived'))
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    file = models.FileField(upload_to='documents/%Y/%m/%d/')
    sender = models.ForeignKey(CustomUser, related_name='sent_documents', on_delete=models.CASCADE)
    current_receiver = models.ForeignKey(CustomUser, related_name='pending_documents', null=True, blank=True, on_delete=models.SET_NULL)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    created_at = models.DateTimeField(auto_now_add=True)
    signed_by = models.ForeignKey(CustomUser, related_name='signed_documents', null=True, blank=True, on_delete=models.SET_NULL)
    signed_at = models.DateTimeField(null=True, blank=True)
    is_external = models.BooleanField(default=False)

class Notification(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    message = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

class Message(models.Model):  # Real-time Chat
    sender = models.ForeignKey(CustomUser, related_name='sent_messages', on_delete=models.CASCADE)
    receiver = models.ForeignKey(CustomUser, related_name='received_messages', on_delete=models.CASCADE)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ['timestamp']

class DocumentLog(models.Model):
    document = models.ForeignKey(Document, on_delete=models.CASCADE)
    actor = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    action = models.CharField(max_length=100)
    notes = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)