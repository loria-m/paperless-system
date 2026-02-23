from django.urls import path
from django.contrib.auth.views import (
    PasswordResetView,
    PasswordResetDoneView,
    PasswordResetConfirmView,
    PasswordResetCompleteView,
)

from . import views

urlpatterns = [
    # ──────────────────────────────────────────────
    # Authentication & registration
    # ──────────────────────────────────────────────
    path('', views.login_view, name='login'),
    path('register/employee/', views.employee_register, name='employee_register'),
    path('logout/', views.logout_view, name='logout'),

    # ──────────────────────────────────────────────
    # Main app pages
    # ──────────────────────────────────────────────
    path('dashboard/', views.dashboard, name='dashboard'),
    path('upload/', views.upload_document, name='upload'),
    path('review/<int:doc_id>/', views.review_document, name='review'),

    # ──────────────────────────────────────────────
    # Notifications & Chat
    # ──────────────────────────────────────────────
    path('notifications/', views.notifications, name='notifications'),
    path('chat/', views.chat, name='chat'),
    path('chat/<int:receiver_id>/', views.chat, name='chat_with'),

    # ──────────────────────────────────────────────
    # Admin-only
    # ──────────────────────────────────────────────
    path('admin/pending-users/', views.pending_users, name='pending_users'),

    # ──────────────────────────────────────────────
    # Password reset (Django built-in views)
    # ──────────────────────────────────────────────
    path('password_reset/',
         PasswordResetView.as_view(template_name='dms/password_reset.html'),
         name='password_reset'),
    path('password_reset/done/',
         PasswordResetDoneView.as_view(template_name='dms/password_reset_done.html'),
         name='password_reset_done'),
    path('reset/<uidb64>/<token>/',
         PasswordResetConfirmView.as_view(template_name='dms/password_reset_confirm.html'),
         name='password_reset_confirm'),
    path('reset/done/',
         PasswordResetCompleteView.as_view(template_name='dms/password_reset_complete.html'),
         name='password_reset_complete'),
]