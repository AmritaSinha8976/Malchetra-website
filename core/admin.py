from django.contrib import admin
from django.utils.html import format_html

from .models import Company, ContactEnquiry


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ['name', 'industry', 'website_url', 'swatch', 'display_order', 'is_active', 'updated_at']
    list_editable = ['display_order', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'industry', 'short_description']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = [
        (None, {'fields': ['name', 'slug', 'industry', 'website_url']}),
        ('Description', {'fields': ['short_description', 'detailed_description']}),
        ('Identity', {'fields': ['logo', 'accent_color']}),
        ('Visibility', {'fields': ['display_order', 'is_active']}),
        ('Timestamps', {'fields': ['created_at', 'updated_at'], 'classes': ['collapse']}),
    ]

    @admin.display(description='Accent')
    def swatch(self, obj):
        return format_html(
            '<span style="display:inline-block;width:18px;height:18px;border-radius:50%;'
            'background:{};border:1px solid #0002"></span>',
            obj.accent_color,
        )


@admin.register(ContactEnquiry)
class ContactEnquiryAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'enquiry_type', 'status', 'submitted_at']
    list_editable = ['status']
    list_filter = ['status', 'enquiry_type', 'submitted_at']
    search_fields = ['name', 'email', 'subject', 'message']
    readonly_fields = ['name', 'email', 'subject', 'enquiry_type', 'message', 'submitted_at']
    date_hierarchy = 'submitted_at'

    def has_add_permission(self, request):
        return False
