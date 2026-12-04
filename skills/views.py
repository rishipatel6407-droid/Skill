from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import LearningRequest, SkillOffer


def home(request):
    skills = SkillOffer.objects.select_related('owner').all().order_by('-id')
    search = request.GET.get('search', '').strip()
    category = request.GET.get('category', '').strip()

    if search:
        skills = skills.filter(
            Q(skill_name__icontains=search) |
            Q(description__icontains=search)
        )
    if category:
        skills = skills.filter(category__icontains=category)

    return render(request, 'skills/home.html', {
        'skills': skills,
        'search': search,
        'category': category,
    })


def add_skill(request):
    if not request.user.is_authenticated:
        return redirect('login')

    if request.method == 'POST':
        skill_name = request.POST.get('skill_name', '').strip()
        description = request.POST.get('description', '').strip()
        category = request.POST.get('category', '').strip()

        if not all([skill_name, description, category]):
            messages.error(request, 'Please complete all fields.')
        else:
            SkillOffer.objects.create(
                owner=request.user,
                skill_name=skill_name,
                description=description,
                category=category,
            )
            messages.success(request, 'Your skill was added successfully!')
            return redirect('dashboard')

    return render(request, 'skills/add_skill.html')


def register(request):
    if request.user.is_authenticated:
        return redirect('skills_home')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')

        if not username or not email or not password:
            messages.error(request, 'Please complete all fields.')
        elif User.objects.filter(username__iexact=username).exists():
            messages.error(request, 'That username is already taken.')
        else:
            try:
                validate_password(password)
            except ValidationError as error:
                for item in error.messages:
                    messages.error(request, item)
            else:
                User.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                )
                messages.success(request, 'Account created. Please log in.')
                return redirect('login')

    return render(request, 'skills/register.html')


def user_login(request):
    if request.user.is_authenticated:
        return redirect('skills_home')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('skills_home')

        messages.error(request, 'Invalid username or password.')

    return render(request, 'skills/login.html')


@require_POST
def user_logout(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('skills_home')


def send_request(request, skill_id):
    if not request.user.is_authenticated:
        return redirect('login')

    skill = get_object_or_404(SkillOffer, id=skill_id)
    if skill.owner_id == request.user.id:
        messages.error(request, "You cannot request your own skill.")
        return redirect('skills_home')

    if request.method == 'POST':
        message = request.POST.get('message', '').strip()
        if not message:
            messages.error(request, 'Please add a short message.')
        else:
            existing_pending = LearningRequest.objects.filter(
                requester=request.user,
                skill=skill,
                status='Pending',
            ).exists()
            if existing_pending:
                messages.info(request, 'You already have a pending request for this skill.')
            else:
                LearningRequest.objects.create(
                    requester=request.user,
                    skill=skill,
                    message=message,
                )
                messages.success(request, 'Your learning request was sent!')
            return redirect('my_requests')

    return render(request, 'skills/send_request.html', {'skill': skill})


def my_requests(request):
    if not request.user.is_authenticated:
        return redirect('login')

    received = LearningRequest.objects.filter(
        skill__owner=request.user
    ).select_related('requester', 'skill').order_by('-created_at')
    sent = LearningRequest.objects.filter(
        requester=request.user
    ).select_related('skill', 'skill__owner').order_by('-created_at')

    return render(request, 'skills/my_requests.html', {
        'received': received,
        'sent': sent,
    })


@require_POST
def update_request(request, request_id, action):
    if not request.user.is_authenticated:
        return redirect('login')
    if action not in ('accept', 'reject'):
        messages.error(request, 'Invalid request action.')
        return redirect('my_requests')

    learning_request = get_object_or_404(
        LearningRequest,
        id=request_id,
        skill__owner=request.user,
    )
    if learning_request.status != 'Pending':
        messages.info(request, 'This request has already been processed.')
        return redirect('my_requests')

    learning_request.status = 'Accepted' if action == 'accept' else 'Rejected'
    learning_request.save(update_fields=['status'])
    messages.success(request, f'Request {learning_request.status.lower()}.')
    return redirect('my_requests')


def dashboard(request):
    if not request.user.is_authenticated:
        return redirect('login')

    my_skills = SkillOffer.objects.filter(owner=request.user).order_by('-id')
    received_count = LearningRequest.objects.filter(
        skill__owner=request.user, status='Pending'
    ).count()
    sent_count = LearningRequest.objects.filter(requester=request.user).count()

    return render(request, 'skills/dashboard.html', {
        'my_skills': my_skills,
        'received_count': received_count,
        'sent_count': sent_count,
    })


def edit_skill(request, skill_id):
    if not request.user.is_authenticated:
        return redirect('login')
    skill = get_object_or_404(SkillOffer, id=skill_id, owner=request.user)

    if request.method == 'POST':
        skill_name = request.POST.get('skill_name', '').strip()
        description = request.POST.get('description', '').strip()
        category = request.POST.get('category', '').strip()
        if not all([skill_name, description, category]):
            messages.error(request, 'Please complete all fields.')
        else:
            skill.skill_name = skill_name
            skill.description = description
            skill.category = category
            skill.save()
            messages.success(request, 'Skill updated successfully!')
            return redirect('dashboard')

    return render(request, 'skills/edit_skill.html', {'skill': skill})


@require_POST
def delete_skill(request, skill_id):
    if not request.user.is_authenticated:
        return redirect('login')
    skill = get_object_or_404(SkillOffer, id=skill_id, owner=request.user)
    skill.delete()
    messages.success(request, 'Skill deleted successfully.')
    return redirect('dashboard')
