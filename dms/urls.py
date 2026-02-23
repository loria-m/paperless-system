# dms/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('upload/', views.upload_document, name='upload'),
    path('inbox/', views.inbox, name='inbox'),
    path('review/<int:doc_id>/', views.review_document, name='review'),
    path('admin/create-user/', views.create_user, name='create_user'),
]