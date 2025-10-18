from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.urls import NoReverseMatch

# Create your views here.

def test_template(request):
    return render(request, "marketplace/base_user.html")

def home(request):
    """Homepage"""
    return render(request, 'marketplace/home.html')


def explore(request):
    """Public explore page (no login needed)."""
    return render(request, 'marketplace/explore.html')


@login_required
def post_login(request):
    """Redirect users after login based on group membership.
    - If in 'moderator' group: try 'moderator_home', or else go back to 'home'.
    - Else: try 'user_home', or else go back to 'home'.
    """
    user = request.user
    if user.groups.filter(name='moderator').exists():
        try:
            return redirect('moderator_home')
        except NoReverseMatch:
            return redirect('home')

    try:
        return redirect('user_home')
    except NoReverseMatch:
        return redirect('home')

@login_required
def user_home(request):
    """User's home page"""
    return render(request, 'marketplace/user_home.html')

@login_required
def moderator_home(request):
    """Moderator's home page"""
    return render(request, 'marketplace/moderator_home.html')

#TODO:@login_required
def user_profile(request):
    """Current User profile page"""
    first_name = request.user.first_name 
    last_name = request.user.last_name
    email = request.user.email
    return render(request, 'marketplace/user_profile.html', {'first_name':first_name,
                                                             'last_name':last_name,
                                                             'email':email})