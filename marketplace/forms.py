from django import forms
from .models import Listing, Message, Chat, UserChat, CustomUser
from django.contrib.auth.forms import UserCreationForm, UserChangeForm

class ListingForm(forms.ModelForm):
    class Meta:
        model = Listing
        fields = ['title', 'description', 'category','condition', 'image']

class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['author', 'content', 'chat']

class ChatForm(forms.ModelForm):
    class Meta:
        model = Chat
        fields = ['listing']

class UserChatForm(forms.ModelForm):
    class Meta:
        model = UserChat
        fields = ['user', 'chat']

class CustomUserEditForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ["image", "nickname", "biography", "giving_away", "looking_for"]
        widgets = {
            "giving_away": forms.CheckboxSelectMultiple,
            "looking_for": forms.CheckboxSelectMultiple,
        }


# These are for CustomUser setup
class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ["username", "first_name", "last_name", "image"]

class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = CustomUser
        fields = ["username", "first_name", "last_name", "image"]