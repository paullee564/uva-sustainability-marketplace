from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.urls import NoReverseMatch
from django.http import HttpResponseForbidden
from .models import Listing, CustomUser
from .forms import ListingForm, CustomUserEditForm


def home(request):
    return render(request, 'marketplace/home.html')

def explore(request):
    return render(request, 'marketplace/explore.html')

@login_required
def post_login(request):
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
    query = request.GET.get('q', '')
    listings = Listing.objects.filter(
        Q(title__icontains=query) | Q(description__icontains=query)
    ).order_by('-created_at') if query else Listing.objects.all().order_by('-created_at')

    context = {
        'listings': listings,
        'query': query,
    }
    return render(request, 'marketplace/listings.html', context)

@login_required
def moderator_home(request):
    """Moderator's home page"""
    return render(request, 'marketplace/moderator_home.html')

@login_required
def add_listing(request):
    if request.method == 'POST':
        form = ListingForm(request.POST, request.FILES)
        if form.is_valid():
            listing = form.save(commit=False)
            listing.owner = request.user
            listing.save()
            return redirect('user_home')
    else:
        form = ListingForm()
    return render(request, 'marketplace/add_listing.html', {'form': form})

@login_required
def listing_detail(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id)
    context = {'listing': listing}
    return render(request, 'marketplace/listing_detail.html', context)


@login_required
def user_profile(request):
    if request.method == 'POST':
        form = CustomUserEditForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
    else:
        form = CustomUserEditForm()
    form = CustomUserEditForm(initial={
        'username':request.user.username,
        'first_name':request.user.first_name,
        'last_name':request.user.last_name,
    })
    
    context = {
        'form':form,
        'email':request.user.email,
        'image':request.user.image,
    }
    
    return render(request, 'marketplace/user_profile.html', context)

def user_public_profile(request, username):
    profile_user = get_object_or_404(CustomUser, username=username)
    user_listings = Listing.objects.filter(owner=profile_user).order_by('-created_at')

    context = {
        'profile_user': profile_user,
        'listings': user_listings,
        'is_own_profile': request.user.is_authenticated and request.user == profile_user,
    }
    return render(request, 'marketplace/user_public_profile.html', context)

@login_required
def my_listings(request):
    query = request.GET.get('q', '')
    if query:
        user_listings = Listing.objects.filter(
        (Q(title__icontains=query) | Q(description__icontains=query)),
        owner=request.user
    ).order_by('-created_at')
    else:
        user_listings = Listing.objects.filter(
        owner=request.user
    ).order_by('-created_at')

    context = {
        'listings': user_listings
    }

    return render(request, 'marketplace/my_listings.html', context)

@login_required
def mod_listings(request):
    query = request.GET.get('q', '')

    if query:
        moderator_listings = Listing.objects.filter(
        (Q(title__icontains=query) | Q(description__icontains=query))
    ).order_by('-created_at')
    else:
        moderator_listings = Listing.objects.all().order_by('-created_at')

    context = {
        'listings': moderator_listings
    }

    return render(request, 'marketplace/moderator_listings.html', context)

@login_required
def edit_listing(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id)

    is_moderator = request.user.groups.filter(name="moderator").exists()

    if not is_moderator and listing.owner != request.user:
        return redirect("user_home")

    if request.method == 'POST':
        form = ListingForm(request.POST, request.FILES, instance=listing)
        if form.is_valid():
            form.save()
            return redirect('my_listings') if not is_moderator else redirect("moderator_listings")
    else:
        form = ListingForm(instance=listing)

    context = {
        'form': form,
        'base': 'marketplace/base_moderator.html' if is_moderator else 'marketplace/base_user.html'
    }

    return render(request, 'marketplace/edit_listing.html', context)

@login_required
def delete_listing(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id)

    is_moderator = request.user.groups.filter(name="moderator").exists()

    if not is_moderator and listing.owner != request.user:
        return redirect("user_home")
    
    if request.method == 'POST':
        listing.delete()

        if is_moderator:
            return redirect('moderator_listings')
        else:
            return redirect('my_listings')
    
    context = {
        'listing': listing,
        'base': 'marketplace/base_moderator.html' if is_moderator else 'marketplace/base_user.html'
    }
        
    return render(request, 'marketplace/delete_confirmation.html', context)

@login_required
def delete_selected(request):
    if request.method == "POST":

        selected_ids = request.POST.getlist('selected_listings')
        listings = Listing.objects.filter(id__in=selected_ids)

        if not listings:
            return redirect("user_home")

        is_moderator = request.user.groups.filter(name="moderator").exists()

        if 'confirm' not in request.POST:
            return render(request, 'marketplace/delete_selected_confirm.html', {'listings': listings, 'base': 'marketplace/base_moderator.html' if is_moderator else 'marketplace/base_user.html', })

        for listing in listings:
            if is_moderator or listing.owner == request.user:
                listing.delete()
        
        if is_moderator:
            return redirect('moderator_listings')
        else:
            return redirect('my_listings')
        
    return HttpResponseForbidden("Invalid request")