from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test

# Create your views here.
def is_moderator(user):
    return user.groups.filter(name='Moderator').exists()

#User has to be logged in and be a moderator to access this view
@login_required
@user_passes_test(is_moderator)
def moderator_dashboard(request):
    return render(request, 'marketplace/moderator_dashboard.html')