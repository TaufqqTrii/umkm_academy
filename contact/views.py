from django.contrib import messages
from django.shortcuts import render, redirect

from .forms import ContactForm


def contact_view(request):
    """UC5 - kirim pesan kontak / konsultasi. Terbuka untuk semua aktor."""
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            msg = form.save(commit=False)
            if request.user.is_authenticated:
                msg.user = request.user
            msg.save()
            messages.success(request, 'Pesan Anda sudah terkirim. Tim UMKM Academy akan segera menghubungi Anda.')
            return redirect('contact')
    else:
        initial = {}
        if request.GET.get('jenis') in ('kontak', 'konsultasi'):
            initial['jenis'] = request.GET['jenis']
        user = request.user
        if user.is_authenticated:
            initial['nama'] = user.get_full_name() or user.username
            initial['email'] = user.email
            profile = getattr(user, 'umkm_profile', None)
            if profile and profile.nomor_wa:
                initial['no_wa'] = profile.nomor_wa
        form = ContactForm(initial=initial)
    return render(request, 'contact/contact_form.html', {'form': form})
