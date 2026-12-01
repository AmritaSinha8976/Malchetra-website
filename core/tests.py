from django.core import mail
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Company, ContactEnquiry


class PageTests(TestCase):
    def setUp(self):
        Company.objects.create(name='Alpha', industry='Testing', short_description='Alpha desc',
                               website_url='https://alpha.example', display_order=1)
        Company.objects.create(name='Hidden', industry='Testing', short_description='Hidden desc',
                               is_active=False)
        Company.objects.create(name='Beta', industry='Testing', short_description='Beta desc',
                               display_order=2, accent_color='#D8CFBD')

    def test_all_pages_render(self):
        for name in ['home', 'about', 'companies', 'contact']:
            with self.subTest(page=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, '<title>')
                if name == 'home':
                    self.assertContains(response, 'data-site-loader')
                else:
                    self.assertNotContains(response, 'data-site-loader')

    def test_companies_are_dynamic_and_ordered(self):
        for name in ['home', 'companies']:
            html = self.client.get(reverse(name)).content.decode()
            self.assertIn('Alpha', html)
            self.assertIn('Beta', html)
            self.assertNotIn('Hidden', html)
            self.assertLess(html.index('Alpha'), html.index('Beta'))

    def test_section_numbers_are_not_rendered(self):
        for name in ['home', 'about', 'companies']:
            with self.subTest(page=name):
                response = self.client.get(reverse(name))
                self.assertNotContains(response, '>01<')
                self.assertNotContains(response, 'class="index"')

    def test_company_without_website_shows_placeholder(self):
        self.assertContains(self.client.get(reverse('companies')), 'Website coming soon')

    def test_contact_details_show_email_and_phone_without_social_footer(self):
        for page in ['home', 'contact']:
            with self.subTest(page=page):
                response = self.client.get(reverse(page))
                self.assertContains(response, 'support@dudewebagency.in')
                self.assertContains(response, 'href="tel:+916901331470">+91 69013 31470</a>')
                self.assertNotContains(response, 'Follow')

    def test_company_brand_logos_render_on_home_and_companies_pages(self):
        Company.objects.create(
            name='ApnaServo',
            slug='apnaservo',
            industry='Home Services',
            short_description='Home services',
        )
        Company.objects.create(
            name='DudeWebAgency',
            slug='dudewebagency',
            industry='Digital Services',
            short_description='Digital services',
        )
        Company.objects.create(
            name='Jholzo',
            slug='jholzo',
            industry='Independent Venture',
            short_description='An independent venture',
            website_url='https://jholzo.com',
        )

        for page in ['home', 'companies']:
            with self.subTest(page=page):
                response = self.client.get(reverse(page))
                self.assertContains(response, '/static/images/logo/apnaservo-logo.png')
                self.assertContains(response, '/static/images/logo/DWA-logo.png')
                self.assertContains(response, '/static/images/logo/jholzo-logo.png')
                if page == 'home':
                    self.assertNotContains(response, 'Three ventures.')
                    self.assertNotContains(response, 'Malchetra Group presents')

    def test_malchetra_logo_variants_match_page_surfaces(self):
        home = self.client.get(reverse('home'))
        self.assertContains(home, '/static/images/logo/Malchetra-1.png')
        self.assertContains(home, '/static/images/logo/Malchetra-3.png')
        self.assertContains(home, '/static/images/logo/Malchetra-4.png')
        about = self.client.get(reverse('about'))
        self.assertContains(about, 'class="page-hero__motif page-hero__tower"')
        self.assertContains(about, '/static/images/logo/tower.png')
        self.assertNotContains(about, '/static/images/logo/Malchetra-2.png')
        self.assertNotContains(about, 'to be supplied by Malchetra Group')

    def test_seed_companies_sets_dudewebagency_website(self):
        call_command('seed_companies')
        company = Company.objects.get(slug='dudewebagency')
        self.assertEqual(company.website_url, 'https://dudewebagency.in')
        jholzo = Company.objects.get(slug='jholzo')
        self.assertEqual(jholzo.website_url, 'https://jholzo.com')

    def test_readable_text_colour_on_accent(self):
        self.assertEqual(Company(accent_color='#33473F').on_accent, '#F7F6F2')
        self.assertEqual(Company(accent_color='#D8CFBD').on_accent, '#171717')

    def test_empty_state_when_no_companies(self):
        Company.objects.all().delete()
        self.assertContains(self.client.get(reverse('home')), 'will appear here soon')

    def test_404_page(self):
        response = self.client.get('/does-not-exist/')
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, 'wandered off', status_code=404)

    def test_robots_and_sitemap(self):
        robots = self.client.get(reverse('robots'))
        self.assertContains(robots, 'Sitemap:')
        sitemap = self.client.get(reverse('sitemap'))
        self.assertEqual(sitemap.status_code, 200)
        self.assertContains(sitemap, '/about/')


class ContactTests(TestCase):
    valid = {
        'name': 'Asha Rao',
        'email': 'asha@example.com',
        'subject': 'Partnership idea',
        'enquiry_type': 'partnership',
        'message': 'We would like to talk about working together.',
    }

    def test_prefill_enquiry_type(self):
        response = self.client.get(reverse('contact') + '?type=careers')
        self.assertContains(response, 'value="careers" selected')

    def test_ignores_invalid_prefill(self):
        response = self.client.get(reverse('contact') + '?type=bogus')
        self.assertEqual(response.status_code, 200)

    def test_valid_submission_is_saved(self):
        response = self.client.post(reverse('contact'), self.valid, follow=True)
        self.assertContains(response, 'Thank you')
        enquiry = ContactEnquiry.objects.get()
        self.assertEqual(enquiry.status, ContactEnquiry.Status.NEW)
        self.assertEqual(enquiry.email, 'asha@example.com')

    def test_invalid_submission_shows_errors(self):
        response = self.client.post(reverse('contact'), {**self.valid, 'email': 'nope', 'message': 'hi'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Enter a valid email address')
        self.assertContains(response, 'at least a sentence')
        self.assertEqual(ContactEnquiry.objects.count(), 0)

    def test_empty_submission_rejected(self):
        response = self.client.post(reverse('contact'), {})
        self.assertContains(response, 'This field is required')
        self.assertEqual(ContactEnquiry.objects.count(), 0)

    def test_honeypot_blocks_bots(self):
        self.client.post(reverse('contact'), {**self.valid, 'website': 'http://spam.example'})
        self.assertEqual(ContactEnquiry.objects.count(), 0)

    def test_csrf_enforced(self):
        from django.test import Client
        strict = Client(enforce_csrf_checks=True)
        self.assertEqual(strict.post(reverse('contact'), self.valid).status_code, 403)

    def test_no_email_is_sent(self):
        self.client.post(reverse('contact'), self.valid)
        self.assertEqual(len(mail.outbox), 0)


class AdminTests(TestCase):
    def test_admin_login_page(self):
        self.assertEqual(self.client.get('/admin/login/').status_code, 200)
