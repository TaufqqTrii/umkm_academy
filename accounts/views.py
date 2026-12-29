from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import (
    DashboardProductForm,
    LoginForm,
    UMKMProfileUpdateForm,
    UMKMRegisterForm,
    UserUpdateForm,
)
from .models import UMKMProfile
from gallery.models import Product


def register_view(request):
    """UC6 - registrasi akun pelaku UMKM."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = UMKMRegisterForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registrasi berhasil! Lengkapi profil dan unggah produk pertama Anda.')
            return redirect('dashboard')
    else:
        form = UMKMRegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """UC7 - login. Mendukung ?next= agar kembali ke halaman yang diminta."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    next_url = request.POST.get('next') or request.GET.get('next', '')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            if next_url and url_has_allowed_host_and_scheme(
                next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
            ):
                return redirect(next_url)
            return redirect('dashboard')
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form, 'next': next_url})


@require_POST
def logout_view(request):
    """UC7 - logout (POST + CSRF, bukan link GET)."""
    logout(request)
    messages.info(request, 'Anda sudah keluar.')
    return redirect('login')


@login_required
def dashboard_view(request):
    """UC8 (profil & logo usaha) dan UC9 (unggah produk ke galeri)."""
    profile, _ = UMKMProfile.objects.get_or_create(user=request.user)
    user_form = UserUpdateForm(instance=request.user)
    profile_form = UMKMProfileUpdateForm(instance=profile)
    product_form = DashboardProductForm()

    if request.method == 'POST':
        if 'update_profile' in request.POST:
            user_form = UserUpdateForm(request.POST, instance=request.user)
            profile_form = UMKMProfileUpdateForm(request.POST, request.FILES, instance=profile)
            if user_form.is_valid() and profile_form.is_valid():
                user_form.save()
                profile_form.save()
                messages.success(request, 'Profil usaha & logo berhasil diperbarui!')
                return redirect('dashboard')

        elif 'add_product' in request.POST:
            product_form = DashboardProductForm(request.POST, request.FILES)
            if not profile.nomor_wa:
                messages.error(request, 'Isi nomor WhatsApp di profil usaha dulu agar pembeli bisa menghubungi Anda.')
            elif product_form.is_valid():
                product = product_form.save(commit=False)
                product.owner = request.user
                product.umkm_name = profile.nama_usaha or request.user.username
                product.whatsapp = profile.nomor_wa
                if settings.GALLERY_REQUIRE_APPROVAL:
                    product.status = Product.STATUS_PENDING
                    messages.success(
                        request,
                        f'Produk "{product.name}" terkirim dan menunggu persetujuan admin sebelum tayang di Etalase.',
                    )
                else:
                    product.status = Product.STATUS_APPROVED
                    messages.success(request, f'Produk "{product.name}" berhasil ditambahkan ke Etalase Galeri!')
                product.save()
                return redirect('dashboard')

    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'product_form': product_form,
        'profile': profile,
        'my_products': request.user.products.all(),
    }
    return render(request, 'accounts/dashboard.html', context)
