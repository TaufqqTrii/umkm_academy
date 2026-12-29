from django.db import migrations


def backfill_owner(apps, schema_editor):
    """Produk lama terhubung ke pemilik hanya lewat nama usaha; sambungkan ke akun."""
    Product = apps.get_model('gallery', 'Product')
    UMKMProfile = apps.get_model('accounts', 'UMKMProfile')
    for profile in UMKMProfile.objects.exclude(nama_usaha=''):
        Product.objects.filter(owner__isnull=True, umkm_name=profile.nama_usaha).update(owner_id=profile.user_id)


class Migration(migrations.Migration):

    dependencies = [
        ('gallery', '0002_moderasi_dan_kontak'),
        ('accounts', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(backfill_owner, migrations.RunPython.noop),
    ]
