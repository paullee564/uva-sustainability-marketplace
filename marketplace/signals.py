from allauth.account.signals import user_signed_up
from django.dispatch import receiver


@receiver(user_signed_up)
def mark_onboarding_needed(request, user, **kwargs):
    user.onboarding_complete = False
    user.save(update_fields=["onboarding_complete"])

