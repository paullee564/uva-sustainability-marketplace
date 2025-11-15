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


class WelcomeProfileForm(forms.ModelForm):
    looking_for = forms.MultipleChoiceField(
        choices=Listing.CATEGORY_CHOICES,
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )
    giving_away = forms.MultipleChoiceField(
        choices=Listing.CATEGORY_CHOICES,
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )

    class Meta:
        model = CustomUser
        fields = ["first_name", "last_name", "nickname", "bio", "looking_for", "giving_away", "image"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # First/last name are populated from Google and are read-only in welcome flow
        self.fields["first_name"].disabled = True
        self.fields["last_name"].disabled = True
        self.fields["first_name"].required = False
        self.fields["last_name"].required = False
        # Initialize multi-selects from instance JSON lists
        if self.instance:
            self.fields["looking_for"].initial = self.instance.looking_for or []
            self.fields["giving_away"].initial = self.instance.giving_away or []
