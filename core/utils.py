import re
from urllib.parse import quote

from django.core.exceptions import ValidationError


def normalize_wa(raw):
    """Ubah nomor WhatsApp ke format internasional tanpa '+' (contoh: 628123456789).

    Menerima "0812-3456-789", "+62 812 3456 789", "62812...", atau "812...".
    """
    digits = re.sub(r'\D', '', raw or '')
    if not digits:
        return ''
    if digits.startswith('0'):
        digits = '62' + digits[1:]
    elif digits.startswith('8'):
        digits = '62' + digits
    return digits


def validate_wa(raw):
    """Normalisasi + validasi panjang nomor; mengembalikan nomor yang sudah rapi."""
    number = normalize_wa(raw)
    if not number.startswith('62') or not (10 <= len(number) <= 15):
        raise ValidationError(
            'Masukkan nomor WhatsApp Indonesia yang valid, contoh: 081234567890.'
        )
    return number


def wa_link(number, text=''):
    """Bangun tautan wa.me dengan teks pesan yang di-encode dengan benar."""
    url = f'https://wa.me/{normalize_wa(number)}'
    if text:
        url += f'?text={quote(text)}'
    return url


def validate_image_size(image, max_mb=5):
    if image and image.size > max_mb * 1024 * 1024:
        raise ValidationError(f'Ukuran gambar maksimal {max_mb} MB.')
