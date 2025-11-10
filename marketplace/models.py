from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    image = models.ImageField(upload_to='profile/', blank=True, null=True)

    def __str__(self):
        return self.username


class Listing(models.Model):
    CATEGORY_CHOICES = [
        ('furniture', 'Furniture'),
        ('electronics', 'Electronics'),
        ('clothes', 'Clothes'),
        ('makeup', 'Makeup'),
        ('books', 'Books'),
        ('toys', 'Toys'),
        ('tools', 'Tools'),
        ('vehicles', 'Vehicles'),
        ('real_estate', 'Real Estate'),
        ('other', 'Other'),
    ]

    CONDITION_CHOICES = [
        ('excellent', 'Excellent'),
        ('good', 'Good'),
        ('fair', 'Fair'),
        ('poor', 'Poor'),
        ('broken', 'Broken'),
    ]

    STATUS_CHOICES = [
        ('flagged', 'Flagged')
    ]

    title = models.CharField(max_length=100)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES, default='good')
    image = models.ImageField(upload_to='listings/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_updated = models.DateTimeField(auto_now=True)
    owner = models.ForeignKey('CustomUser', on_delete=models.CASCADE)
    flagged = models.IntegerField(default=0)
    flagged_by = models.ManyToManyField(CustomUser, related_name="flagged_listings", blank=True)

    def __str__(self):
        return self.title

class Chat(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey('CustomUser', on_delete=models.CASCADE)
    listing = models.ForeignKey('Listing', on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.id}"
    
class Message(models.Model):
    author = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    chat = models.ForeignKey('Chat', on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.chat}-{self.author}-{self.created_at}"
    
class UserChat(models.Model):
    user = models.ForeignKey('CustomUser', on_delete=models.CASCADE)
    chat = models.ForeignKey('Chat', on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.chat}-{self.user}"