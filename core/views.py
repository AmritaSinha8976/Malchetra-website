from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET

from .forms import ContactForm
from .models import ContactEnquiry


def home(request):
    return render(request, 'pages/home.html')


def about(request):
    return render(request, 'pages/about.html')


def companies(request):
    return render(request, 'pages/companies.html')


def contact(request):
    valid_types = {value for value, _ in ContactEnquiry.EnquiryType.choices}

    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                'Thank you. Your message has been received and we will get back to you.',
            )
            return redirect('contact')
        messages.error(request, 'Please correct the highlighted fields and try again.')
    else:
        initial = {}
        requested_type = request.GET.get('type', '')
        if requested_type in valid_types:
            initial['enquiry_type'] = requested_type
        form = ContactForm(initial=initial)

    return render(request, 'pages/contact.html', {'form': form})


@require_GET
def robots_txt(request):
    lines = [
        'User-agent: *',
        'Disallow: /admin/',
        f'Sitemap: {request.build_absolute_uri("/sitemap.xml")}',
    ]
    return HttpResponse('\n'.join(lines) + '\n', content_type='text/plain')


def page_not_found(request, exception=None):
    return render(request, '404.html', status=404)
