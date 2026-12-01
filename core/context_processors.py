from django.conf import settings

from .models import Company


def site(request):
    """Data needed by the shared layout (nav, footer, SEO) on every page.

    `companies` is evaluated once per request and reused by views and the
    footer, so adding a company in Django Admin updates the whole site.
    """
    contact = settings.SITE_CONTACT
    return {
        'companies': list(Company.objects.active()),
        'site_name': 'Malchetra Group',
        'site_url': settings.SITE_URL,
        'contact': contact,
        'socials': [{'label': label, 'url': url} for label, url in settings.SITE_SOCIAL],
        'canonical_url': settings.SITE_URL + request.path,
    }
