
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from .forms import StudentRegistrationForm
from .models import Assignment
from datetime import date


# Student Registration
def register_user(request):
    if request.user.is_authenticated:
        return redirect('home')

    form = StudentRegistrationForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)

        User = get_user_model()

        if User.objects.count() == 1:
            Assignment.objects.filter(user__isnull=True).update(user=user)

        return redirect('home')

    return render(request, 'planner/register.html', {'form': form})


# Student Login
def login_user(request):
    if request.user.is_authenticated:
        return redirect('home')

    form = AuthenticationForm(request, data=request.POST or None)

    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        return redirect('home')

    return render(request, 'planner/login.html', {'form': form})


# Student Logout
@login_required
def logout_user(request):
    if request.method == 'POST':
        logout(request)

    return redirect('login')


# Home Page
@login_required
def home(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        subject = request.POST.get('subject')
        due_date = request.POST.get('due_date')
        priority = request.POST.get('priority', 'Medium')

        Assignment.objects.create(
            user=request.user,
            title=title,
            subject=subject,
            due_date=due_date,
            priority=priority
        )
        return redirect('home')

    search = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')
    sort_by = request.GET.get('sort', '')

    all_assignments = Assignment.objects.filter(user=request.user)
    today = date.today()

    assignments = all_assignments.filter(
        title__icontains=search
    ) | all_assignments.filter(
        subject__icontains=search
    )

    if status_filter == 'Pending':
        assignments = assignments.filter(status='Pending')
    elif status_filter == 'Completed':
        assignments = assignments.filter(status='Completed')

    if sort_by == 'date_asc':
        assignments = assignments.order_by('due_date')
    elif sort_by == 'date_desc':
        assignments = assignments.order_by('-due_date')

    for assignment in assignments:
        if assignment.status != 'Completed':
            days_left = (assignment.due_date - today).days

            if days_left < 0:
                assignment.reminder = 'Overdue!'
            elif days_left == 0:
                assignment.reminder = 'Due Today!'
            elif days_left <= 3:
                assignment.reminder = 'Due Soon!'
            else:
                assignment.reminder = ''
        else:
            assignment.reminder = ''

    total = all_assignments.count()
    pending = all_assignments.filter(status='Pending').count()
    completed = all_assignments.filter(status='Completed').count()

    context = {
        'assignments': assignments,
        'total': total,
        'pending': pending,
        'completed': completed,
        'search': search,
        'status_filter': status_filter,
        'sort_by': sort_by,
    }

    return render(request, 'planner/home.html', context)


# Mark as Completed
@login_required
def complete_assignment(request, id):
    assignment = get_object_or_404(
        Assignment, id=id, user=request.user
    )
    assignment.status = 'Completed'
    assignment.save()
    return redirect('home')


# Delete Assignment
@login_required
def delete_assignment(request, id):
    assignment = get_object_or_404(
        Assignment, id=id, user=request.user
    )
    assignment.delete()
    return redirect('home')


# Edit Assignment
@login_required
def edit_assignment(request, id):
    assignment = get_object_or_404(
        Assignment, id=id, user=request.user
    )

    if request.method == 'POST':
        assignment.title = request.POST.get('title')
        assignment.subject = request.POST.get('subject')
        assignment.due_date = request.POST.get('due_date')
        assignment.priority = request.POST.get('priority', 'Medium')
        assignment.save()
        return redirect('home')

    return render(request, 'planner/edit.html', {
        'assignment': assignment
    })
