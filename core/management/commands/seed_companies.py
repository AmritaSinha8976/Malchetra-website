from django.core.management.base import BaseCommand

from core.models import Company

COMPANIES = [
    {
        'name': 'ApnaServo',
        'slug': 'apnaservo',
        'industry': 'Home Services & Technology',
        'short_description': (
            'A technology-driven platform making everyday home services more '
            'accessible, reliable and convenient.'
        ),
        'detailed_description': (
            'ApnaServo connects households with skilled service professionals for everyday needs: '
            'plumbing, electrical repairs, AC servicing, home cleaning, appliance repair, carpentry '
            'and other household maintenance.\n\n'
            'Built around simple booking and dependable service, it is based in Guwahati, Assam.'
        ),
        'website_url': 'https://apnaservo.com',
        'accent_color': '#33473F',
        'display_order': 1,
    },
    {
        'name': 'DudeWebAgency',
        'slug': 'dudewebagency',
        'industry': 'Digital Services & Technology',
        'short_description': (
            'An independent digital business creating digital solutions and helping '
            'businesses establish and grow their online presence.'
        ),
        'detailed_description': (
            'DudeWebAgency is a digital agency that operates independently under Malchetra Group. '
            'Its work covers website development, creative services and technology-related offerings.'
        ),
        'website_url': 'https://dudewebagency.in',
        'accent_color': '#D8CFBD',
        'display_order': 2,
    },
    {
        'name': 'Jholzo',
        'slug': 'jholzo',
        'industry': 'Independent Venture',
        'short_description': (
            'An independent venture under Malchetra Group. Visit Jholzo to learn more.'
        ),
        'detailed_description': '',
        'website_url': 'https://jholzo.com',
        'accent_color': '#D8CFBD',
        'display_order': 3,
    },
]


class Command(BaseCommand):
    help = 'Create or update the initial Malchetra Group companies (safe to run repeatedly).'

    def handle(self, *args, **options):
        for data in COMPANIES:
            company, created = Company.objects.update_or_create(slug=data['slug'], defaults=data)
            self.stdout.write(f'{"Created" if created else "Updated"}: {company.name}')
        self.stdout.write(self.style.WARNING(
            'Review company accent colours in Django Admin; they are placeholders until confirmed.'
        ))
