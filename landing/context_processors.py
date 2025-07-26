from django.conf import settings


def public_contact(request):
    return {"public_contact_email": settings.PUBLIC_CONTACT_EMAIL}
