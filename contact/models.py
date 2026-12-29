from django.conf import settings
from django.db import models
from django.utils import timezone


class ContactMessage(models.Model):
    """UC5 - pesan kontak / permintaan konsultasi dari pengunjung atau pelaku UMKM."""
    JENIS_CHOICES = [
        ('kontak', 'Pertanyaan Umum'),
        ('konsultasi', 'Konsultasi Bisnis'),
    ]

    jenis = models.CharField(max_length=12, choices=JENIS_CHOICES, default='kontak', verbose_name="Jenis Pesan")
    nama = models.CharField(max_length=100, verbose_name="Nama")
    email = models.EmailField(verbose_name="Email")
    no_wa = models.CharField(max_length=20, blank=True, verbose_name="Nomor WhatsApp (opsional)")
    subjek = models.CharField(max_length=150, verbose_name="Subjek")
    pesan = models.TextField(verbose_name="Pesan")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='contact_messages',
    )
    created_at = models.DateTimeField(default=timezone.now)
    is_read = models.BooleanField(default=False, verbose_name="Sudah dibaca")

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Pesan Kontak'
        verbose_name_plural = 'Pesan Kontak'

    def __str__(self):
        return f'[{self.get_jenis_display()}] {self.subjek} - {self.nama}'
