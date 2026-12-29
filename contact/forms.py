from django import forms

from core.utils import validate_wa
from .models import ContactMessage


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['jenis', 'nama', 'email', 'no_wa', 'subjek', 'pesan']
        widgets = {
            'jenis': forms.Select(attrs={'class': 'form-select'}),
            'nama': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'no_wa': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '081234567890'}),
            'subjek': forms.TextInput(attrs={'class': 'form-control'}),
            'pesan': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
        }

    def clean_no_wa(self):
        value = self.cleaned_data.get('no_wa', '')
        return validate_wa(value) if value else ''
