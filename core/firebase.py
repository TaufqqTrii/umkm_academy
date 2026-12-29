"""Koneksi Firebase (Firestore) - sengaja malas (lazy).

Aplikasi tetap berjalan tanpa firebase-admin atau kredensial. Paket hanya
di-import ketika `get_firestore_client()` benar-benar dipanggil.

Cara mengaktifkan (lihat README):
  1. pip install -r requirements-firebase.txt
  2. Simpan service account sebagai firebase-credentials.json (JANGAN di-commit)
  3. set FIREBASE_ENABLED=1
"""
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured


def get_firestore_client():
    if not settings.FIREBASE_ENABLED:
        raise ImproperlyConfigured(
            'Firebase belum aktif. Set environment variable FIREBASE_ENABLED=1.'
        )
    try:
        import firebase_admin
        from firebase_admin import credentials, firestore
    except ImportError as exc:  # pragma: no cover
        raise ImproperlyConfigured(
            'Paket firebase-admin belum terpasang: '
            'pip install -r requirements-firebase.txt'
        ) from exc

    if not firebase_admin._apps:
        firebase_admin.initialize_app(
            credentials.Certificate(str(settings.FIREBASE_CREDENTIALS))
        )
    return firestore.client()
