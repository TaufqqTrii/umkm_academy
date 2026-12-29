from django.conf import settings
from django.db import models
from django.utils import timezone

from core.utils import validate_image_size, wa_link


class ProductQuerySet(models.QuerySet):
    def published(self):
        """Hanya produk yang sudah disetujui admin (tampil di etalase publik)."""
        return self.filter(status=Product.STATUS_APPROVED)


class Product(models.Model):
    CATEGORY_CHOICES = [
        ('kuliner', 'Kuliner & Minuman'),
        ('fashion', 'Fashion & Batik'),
        ('kerajinan', 'Kerajinan Tangan'),
        ('jasa', 'Jasa & Kreatif'),
    ]

    STATUS_PENDING = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'
    STATUS_CHOICES = [
        (STATUS_PENDING, 'Menunggu Moderasi'),
        (STATUS_APPROVED, 'Tayang'),
        (STATUS_REJECTED, 'Ditolak'),
    ]

    name = models.CharField(max_length=150, verbose_name="Nama Produk")
    umkm_name = models.CharField(max_length=150, verbose_name="Nama Usaha UMKM")
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='kuliner', verbose_name="Kategori")
    price = models.PositiveIntegerField(verbose_name="Harga (Rp)")
    description = models.TextField(verbose_name="Deskripsi Produk")
    image = models.ImageField(upload_to='gallery/', verbose_name="Foto Produk", validators=[validate_image_size])
    whatsapp = models.CharField(max_length=20, help_text="Contoh: 6281234567890", verbose_name="Nomor WhatsApp")
    created_at = models.DateTimeField(default=timezone.now)

    # Pemilik produk (pelaku UMKM yang mengunggah). Kosong untuk produk yang diinput admin.
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='products', verbose_name="Pemilik",
    )
    # UC10 - moderasi konten oleh admin.
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_APPROVED, db_index=True)
    moderation_note = models.CharField(
        max_length=255, blank=True, verbose_name="Catatan moderasi",
        help_text="Alasan jika produk ditolak (terlihat oleh pemilik).",
    )

    objects = ProductQuerySet.as_manager()

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.umkm_name}"

    @property
    def whatsapp_url(self):
        text = f"Halo {self.umkm_name}, saya tertarik dengan produk {self.name} di UMKM Academy"
        return wa_link(self.whatsapp, text)
