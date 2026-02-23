# dms/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Document, DocumentLog, CustomUser, Department
from .forms import DocumentForm, UserCreationForm
from .utils import apply_e_signature
from django.http import HttpResponseForbidden

def role_required(allowed_roles):
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            if request.user.role in allowed_roles:
                return view_func(request, *args, **kwargs)
            messages.error(request, "You do not have permission to perform this action.")
            return redirect('dashboard')
        return wrapper
    return decorator

# ===================== AUTH =====================
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password1'])
            user.save()
            messages.success(request, "Account created! Login now.")
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'dms/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        messages.error(request, "Invalid credentials")
    return render(request, 'dms/login.html')

@login_required
def logout_view(request):
    logout(request)
    return redirect('login')

# ===================== DASHBOARD (role-based) =====================
@login_required
def dashboard(request):
    context = {
        'pending': Document.objects.filter(current_receiver=request.user, status__in=['sent', 'under_review']),
        'my_sent': Document.objects.filter(sender=request.user),
        'departments': Department.objects.all(),
    }
    if request.user.role == 'super_admin':
        context['users'] = CustomUser.objects.all()
    return render(request, 'dms/dashboard.html', context)

# ===================== DOCUMENTS =====================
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
            DocumentLog.objects.create(document=doc, actor=request.user, action='Uploaded & Sent', notes='To Dept Head')
            messages.success(request, "Document sent successfully!")
            return redirect('dashboard')
    else:
        form = DocumentForm()
    return render(request, 'dms/upload.html', {'form': form})

@login_required
@role_required(['dept_head', 'executive', 'governor'])
def review_document(request, doc_id):
    doc = get_object_or_404(Document, id=doc_id)
    if request.method == 'POST':
        action = request.POST.get('action')
        notes = request.POST.get('notes', '')
        if action == 'approve':
            doc.status = 'approved'
            doc.current_receiver = None   # next stage
            DocumentLog.objects.create(document=doc, actor=request.user, action='Approved', notes=notes)
            messages.success(request, "Document approved!")
        elif action == 'reject':
            doc.status = 'rejected'
            doc.current_receiver = doc.sender
            DocumentLog.objects.create(document=doc, actor=request.user, action='Rejected', notes=notes)
            messages.warning(request, "Document rejected and returned.")
        elif action == 'e_sign' and request.user.role in ['governor', 'executive']:
            apply_e_signature(doc, request.user)
            messages.success(request, "Document E-Signed successfully!")
        doc.save()
        return redirect('dashboard')
    return render(request, 'dms/review.html', {'document': doc})

@login_required
def inbox(request):
    docs = Document.objects.filter(current_receiver=request.user)
    return render(request, 'dms/inbox.html', {'docs': docs})

# Super Admin only
@login_required
@role_required(['super_admin'])
def create_user(request):
    # same as register but with role control
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password1'])
            user.save()
            messages.success(request, f"User {user.username} created.")
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'dms/create_user.html', {'form': form})