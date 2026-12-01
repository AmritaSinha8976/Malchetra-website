from django import forms

from .models import ContactEnquiry


class ContactForm(forms.ModelForm):
    # Honeypot: real visitors never see or fill this field.
    website = forms.CharField(required=False, widget=forms.TextInput(attrs={
        'tabindex': '-1',
        'autocomplete': 'off',
    }))

    class Meta:
        model = ContactEnquiry
        fields = ['name', 'email', 'subject', 'enquiry_type', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'autocomplete': 'name', 'placeholder': 'Your full name'}),
            'email': forms.EmailInput(attrs={'autocomplete': 'email', 'placeholder': 'you@example.com'}),
            'subject': forms.TextInput(attrs={'placeholder': 'What is this about?'}),
            'message': forms.Textarea(attrs={'rows': 6, 'placeholder': 'Tell us a little more'}),
        }
        labels = {
            'name': 'Full name',
            'email': 'Email address',
            'enquiry_type': 'Enquiry type',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['enquiry_type'].choices = ContactEnquiry.EnquiryType.choices
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'field__control')

    def clean_name(self):
        name = ' '.join(self.cleaned_data['name'].split())
        if len(name) < 2:
            raise forms.ValidationError('Please enter your full name.')
        return name

    def clean_subject(self):
        subject = ' '.join(self.cleaned_data['subject'].split())
        if len(subject) < 3:
            raise forms.ValidationError('Please add a short subject.')
        return subject

    def clean_message(self):
        message = self.cleaned_data['message'].strip()
        if len(message) < 10:
            raise forms.ValidationError('Please write at least a sentence so we can help.')
        return message

    def clean_website(self):
        if self.cleaned_data.get('website'):
            raise forms.ValidationError('Spam detected.')
        return ''
