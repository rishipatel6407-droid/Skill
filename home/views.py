from django.shortcuts import redirect


def index(request):
    return redirect('skills_home')
