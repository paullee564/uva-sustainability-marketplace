from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test

# Create your views here.
def is_moderator(user):
    return user.groups.filter(name='Moderator').exists()

@login_required
@user_passes_test(is_moderator)
def moderator_dashboard(request):
    return render(request, 'marketplace/moderator_dashboard.html')