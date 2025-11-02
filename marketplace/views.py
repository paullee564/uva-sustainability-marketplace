from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.urls import NoReverseMatch
from .models import Listing, Message, Chat, UserChat, CustomUser
from .forms import ListingForm, CustomUserEditForm
import asyncio
from typing import AsyncGenerator
from django.http import HttpRequest, StreamingHttpResponse, HttpResponse, HttpResponseForbidden
import json
from asgiref.sync import sync_to_async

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
    context = {'listing': listing, 'is_owner': listing.owner.id == request.user.id}
    print(listing.owner.id == request.user.id)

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

# Direct Messaging
# Adapted from Tom Dekan (https://tomdekan.com/articles/instant-messenger)

@login_required  
def my_chats(request):
    user_chats = UserChat.objects.filter(user = request.user)
    chats = Chat.objects.filter(id__in=map(lambda user_chat : user_chat.chat.id, user_chats)).order_by('-created_at')
    return render(request, 'marketplace/my_chats.html', {'chats':chats})

@login_required  
def chat(request, chat_id):
    chat = Chat.objects.get(id=chat_id)

    # Checking if user is allowed in the chat
    allowed_user_ids = UserChat.objects.filter(chat = chat).values_list("user", flat=True)
    if (request.user.id not in allowed_user_ids):
        return redirect('user_home')

    return render(request, 'marketplace/chat.html', {'chat': chat, 'user':request.user})

@login_required
def create_chat(request):
    other_user_id = request.GET.get("user")
    other_user = CustomUser.objects.get(id=other_user_id)

    listing_id = request.GET.get("listing")
    listing = Listing.objects.get(id=listing_id)

    # Check if chat already exists
    existing_chats = Chat.objects.filter(listing = listing_id) # Check that there are chats with this listing
    if (existing_chats):
        user_chat = UserChat.objects.filter(user = request.user.id, chat__in = existing_chats)
        if (user_chat): # Check that this user has the chat
            return redirect(f'/chat/{user_chat.first().chat.id}/')

    # Chat does not already exist
    new_chat = Chat.objects.create(listing = listing)
    UserChat.objects.create(user = other_user, chat = new_chat)
    UserChat.objects.create(user = request.user, chat = new_chat)

    return redirect(f'/chat/{new_chat.id}/')

@login_required
def create_message(request: HttpRequest) -> HttpResponse:
    content = request.POST.get("content")
    chat_id = request.GET.get("chat_id")
    chat = Chat.objects.get(id=chat_id)

    if content:
        Message.objects.create(author=request.user, content=content, chat=chat)
        return HttpResponse(status=201)
    else:
        return HttpResponse(status=200)

@login_required  
async def stream_chat_messages(request: HttpRequest) -> StreamingHttpResponse:
    chat_id = request.GET.get("chat_id")
    chat = await sync_to_async(Chat.objects.get)(id=chat_id)
    
    """
    Streams chat messages to the client as we create messages.
    """
    async def event_stream():
        """
        We use this function to send a continuous stream of data
        to the connected clients.
        """
        async for message in get_existing_messages():
            yield message
 
        last_id = await get_last_message_id()
 
        # Continuously check for new messages
        while True:
            new_messages = Message.objects.filter(chat=chat).filter(id__gt=last_id).order_by('created_at').values(
                'id', 'author__first_name', 'content'
            )
            async for message in new_messages:
                yield f"data: {json.dumps(message)}\n\n"
                last_id = message['id']
            await asyncio.sleep(0.1)  # Adjust sleep time as needed to reduce db queries.
 
    async def get_existing_messages() -> AsyncGenerator:
        messages = Message.objects.filter(chat=chat).order_by('created_at').values(
            'id', 'author__first_name', 'content'
        )
        async for message in messages:
            yield f"data: {json.dumps(message)}\n\n"
 
    async def get_last_message_id() -> int:
        last_message = await Message.objects.filter(chat=chat).alast()
        return last_message.id if last_message else 0
 
    return StreamingHttpResponse(event_stream(), content_type='text/event-stream')
