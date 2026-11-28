
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    path('register/', views.register_user, name='register'),
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_user, name='logout'),

    # Forgot Password
    path(
        'password-reset/',
        auth_views.PasswordResetView.as_view(
            template_name='planner/password_reset.html',
            email_template_name='planner/password_reset_email.html',
            subject_template_name='planner/password_reset_subject.txt',
        ),
        name='password_reset'
    ),

    # Email Sent
    path(
        'password-reset/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='planner/password_reset_done.html'
        ),
        name='password_reset_done'
    ),

    # Set New Password
    path(
        'reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='planner/password_reset_confirm.html'
        ),
        name='password_reset_confirm'
    ),

    # Password Changed
    path(
        'reset/done/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='planner/password_reset_complete.html'
        ),
        name='password_reset_complete'
    ),

    path('complete/<int:id>/', views.complete_assignment, name='complete'),
    path('delete/<int:id>/', views.delete_assignment, name='delete'),
    path('edit/<int:id>/', views.edit_assignment, name='edit'),
]
