from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from core.utils import validate_wa
from gallery.models import Product
from .models import UMKMProfile


class BootstrapMixin:
    """Beri class Bootstrap pada semua field yang belum punya class."""

    def _style_fields(self):
        for field in self.fields.values():
            w = field.widget
            if 'class' in w.attrs:
                continue
            if isinstance(w, forms.Select):
                w.attrs['class'] = 'form-select'
            elif isinstance(w, forms.ClearableFileInput):
                w.attrs['class'] = 'form-control'
            else:
                w.attrs['class'] = 'form-control'


class LoginForm(BootstrapMixin, AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()


class UMKMRegisterForm(BootstrapMixin, UserCreationForm):
    email = forms.EmailField(required=True)
    nama_usaha = forms.CharField(max_length=100, label='Nama usaha')
    kategori_usaha = forms.CharField(max_length=100, label='Kategori usaha')
    nomor_wa = forms.CharField(max_length=20, label='Nomor WhatsApp', help_text='Contoh: 081234567890')
    alamat_usaha = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), label='Alamat usaha')
    deskripsi_singkat = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3}),
        required=False,
        label='Deskripsi singkat',
    )
    logo_usaha = forms.ImageField(required=False, label='Logo usaha')

    class Meta:
        model = User
        fields = [
            'username', 'email', 'password1', 'password2',
            'nama_usaha', 'kategori_usaha', 'nomor_wa',
            'alamat_usaha', 'deskripsi_singkat', 'logo_usaha'
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()

    def clean_nomor_wa(self):
        return validate_wa(self.cleaned_data['nomor_wa'])

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Email ini sudah terdaftar.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']

        if commit:
            user.save()
            profile, created = UMKMProfile.objects.get_or_create(
                user=user
            )
            profile.nama_usaha = self.cleaned_data['nama_usaha']
            profile.kategori_usaha = self.cleaned_data['kategori_usaha']
            profile.nomor_wa = self.cleaned_data['nomor_wa']
            profile.alamat_usaha = self.cleaned_data['alamat_usaha']
            profile.deskripsi_singkat = self.cleaned_data[
                'deskripsi_singkat'
            ]
            profile.logo_usaha = self.cleaned_data.get('logo_usaha')
            profile.save()

        return user


class UserUpdateForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()


class UMKMProfileUpdateForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = UMKMProfile
        fields = [
            'nama_usaha',
            'kategori_usaha',
            'nomor_wa',
            'alamat_usaha',
            'deskripsi_singkat',
            'logo_usaha'
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()

    def clean_nomor_wa(self):
        return validate_wa(self.cleaned_data['nomor_wa'])


class DashboardProductForm(forms.ModelForm):
    """UC9 - form unggah produk dari dashboard pelaku UMKM."""

    class Meta:
        model = Product
        fields = ['name', 'category', 'price', 'description', 'image']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Contoh: Es Teh Kampul Segar'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Contoh: 5000', 'min': 0}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Deskripsi singkat keunggulan produk...'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }
