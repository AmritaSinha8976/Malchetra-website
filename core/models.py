import re

from django.core.validators import RegexValidator
from django.db import models
from django.utils.text import slugify

HEX_COLOR_VALIDATOR = RegexValidator(
    regex=r'^#[0-9A-Fa-f]{6}$',
    message='Enter a colour as a 6-digit hex code, for example #33473F.',
)


class CompanyQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True)


class Company(models.Model):
    """A business that sits under the Malchetra Group umbrella."""

    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    logo = models.ImageField(
        upload_to='companies/logos/',
        blank=True,
        help_text='Optional. A transparent PNG/SVG-style logo works best. '
                  'Without one, the company name is shown as a wordmark.',
    )
    industry = models.CharField(max_length=120, help_text='Example: Home Services & Technology')
    short_description = models.CharField(max_length=300)
    detailed_description = models.TextField(
        blank=True,
        help_text='Shown on the Our Companies page. Separate paragraphs with a blank line.',
    )
    website_url = models.URLField(
        blank=True,
        help_text='Leave blank if the company has no website yet; the site will show "Website coming soon".',
    )
    accent_color = models.CharField(
        max_length=7,
        default='#B9B4A9',
        validators=[HEX_COLOR_VALIDATOR],
        help_text="The company's own colour, used for its panel and hover state.",
    )
    display_order = models.PositiveIntegerField(default=0, help_text='Lower numbers appear first.')
    is_active = models.BooleanField(default=True, help_text='Only active companies appear on the website.')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = CompanyQuerySet.as_manager()

    class Meta:
        ordering = ['display_order', 'name']
        verbose_name_plural = 'companies'

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def on_accent(self):
        """Readable text colour (charcoal or warm white) for the accent background."""
        match = re.fullmatch(r'#([0-9A-Fa-f]{6})', self.accent_color or '')
        if not match:
            return '#171717'
        value = match.group(1)
        channels = [int(value[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
        luminance = 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]
        return '#171717' if luminance > 0.35 else '#F7F6F2'

    @property
    def detailed_paragraphs(self):
        text = self.detailed_description.strip()
        if not text:
            return []
        return [p.strip() for p in re.split(r'\n\s*\n', text) if p.strip()]


class ContactEnquiry(models.Model):
    class EnquiryType(models.TextChoices):
        BUSINESS = 'business', 'Business enquiry'
        PARTNERSHIP = 'partnership', 'Partnership'
        COLLABORATION = 'collaboration', 'Collaboration'
        CAREERS = 'careers', 'Careers'
        GENERAL = 'general', 'General enquiry'

    class Status(models.TextChoices):
        NEW = 'new', 'New'
        IN_PROGRESS = 'in_progress', 'In progress'
        RESOLVED = 'resolved', 'Resolved'
        ARCHIVED = 'archived', 'Archived'

    name = models.CharField('full name', max_length=120)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    enquiry_type = models.CharField(max_length=20, choices=EnquiryType.choices, default=EnquiryType.GENERAL)
    message = models.TextField(max_length=5000)
    submitted_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW)

    class Meta:
        ordering = ['-submitted_at']
        verbose_name_plural = 'contact enquiries'

    def __str__(self):
        return f'{self.name}: {self.subject}'
