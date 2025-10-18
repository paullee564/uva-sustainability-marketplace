from django.shortcuts import render

# Create your views here.

def test_template(request):
    return render(request, "marketplace/base_user.html")