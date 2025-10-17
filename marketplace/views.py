from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.urls import NoReverseMatch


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
