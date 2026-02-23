from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.views import PasswordResetView, PasswordResetDoneView, PasswordResetConfirmView, PasswordResetCompleteView
from .models import Document, Notification, Message, CustomUser
from .forms import DocumentForm, CustomUserCreationForm
from .utils import apply_e_signature
from .tasks import send_email_task
from django.db.models import Q

def role_required(roles):
    def decorator(view):
        def wrapper(request, *args, **kwargs):
            if request.user.role in roles:
                return view(request, *args, **kwargs)
            messages.error(request, "Access Denied")
            return redirect('dashboard')
        return wrapper
    return decorator

# AUTH
def login_view(request):
    if request.method == 'POST':
        user = authenticate(username=request.POST['username'], password=request.POST['password'])
        if user and user.status == 'approved':
            login(request, user)
            return redirect('dashboard')
        messages.error(request, "Invalid credentials or account not approved")
    return render(request, 'dms/login.html')

def employee_register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'employee'
            user.status = 'pending'
            user.set_password(form.cleaned_data['password1'])
            user.save()
            messages.success(request, "Registration submitted. Waiting for admin approval.")
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'dms/employee_register.html', {'form': form})

@login_required
def dashboard(request):
    pending = Document.objects.filter(current_receiver=request.user)
    context = {'pending': pending, 'my_sent': Document.objects.filter(sender=request.user)}
    return render(request, 'dms/dashboard.html', context)

@login_required
def upload_document(request):
    if request.method == 'POST':
        form = DocumentForm(request.POST, request.FILES)
        if form.is_valid():
            doc = form.save(commit=False)
            doc.sender = request.user
            doc.current_receiver = request.user.department.head if request.user.department else None
            doc.status = 'sent'
            doc.save()
            messages.success(request, "Document sent!")
            return redirect('dashboard')
    else:
        form = DocumentForm()
    return render(request, 'dms/upload.html', {'form': form})

@login_required
def review_document(request, doc_id):
    doc = get_object_or_404(Document, id=doc_id)
    if request.method == 'POST':
        action = request.POST.get('action')
        notes = request.POST.get('notes')
        if action == 'approve':
            doc.status = 'approved'
        elif action == 'e_sign':
            apply_e_signature(doc, request.user)
        # ... other actions
        doc.save()
        return redirect('dashboard')
    return render(request, 'dms/review.html', {'document': doc})

# Notifications
@login_required
def notifications(request):
    notifs = Notification.objects.filter(user=request.user, is_read=False)
    return render(request, 'dms/notifications.html', {'notifs': notifs})

# Chat
@login_required
def chat(request, receiver_id=None):
    users = CustomUser.objects.exclude(id=request.user.id)
    messages_list = []
    receiver = None
    if receiver_id:
        receiver = get_object_or_404(CustomUser, id=receiver_id)
        messages_list = Message.objects.filter(
            (Q(sender=request.user) & Q(receiver=receiver)) |
            (Q(sender=receiver) & Q(receiver=request.user))
        )
    return render(request, 'dms/chat.html', {'users': users, 'receiver': receiver, 'messages': messages_list})

# Admin pending users
@login_required
@role_required(['super_admin'])
def pending_users(request):
    pending = CustomUser.objects.filter(status='pending')
    if request.method == 'POST':
        user = get_object_or_404(CustomUser, id=request.POST.get('user_id'))
        user.status = request.POST.get('action')
        user.save()
        messages.success(request, f"User {user.username} {user.status}")
        return redirect('pending_users')
    return render(request, 'dms/pending_users.html', {'pending': pending})

def logout_view(request):
    logout(request)
    return redirect('login')