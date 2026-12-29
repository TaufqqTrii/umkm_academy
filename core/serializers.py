"""Skema dokumen Firestore untuk setiap model Django.

Satu tempat untuk menentukan bentuk data di Firestore. ID dokumen = primary key
Django (string), jadi sinkronisasi berulang bersifat upsert (tidak menggandakan).
"""
from .utils import normalize_wa

COLLECTIONS = {
    'products': 'products',
    'profiles': 'umkm_profiles',
    'messages': 'contact_messages',
    'articles': 'articles',
}


def product_doc(p):
    return {
        'nama': p.name,
        'nama_usaha': p.umkm_name,
        'kategori': p.category,
        'harga': p.price,
        'deskripsi': p.description,
        'gambar': p.image.name if p.image else '',
        'whatsapp': normalize_wa(p.whatsapp),
        'status': p.status,
        'catatan_moderasi': p.moderation_note,
        'owner_username': p.owner.username if p.owner_id else None,
        'dibuat': p.created_at,
    }


def profile_doc(pr):
    return {
        'username': pr.user.username,
        'email': pr.user.email,
        'nama_usaha': pr.nama_usaha,
        'kategori_usaha': pr.kategori_usaha,
        'whatsapp': normalize_wa(pr.nomor_wa),
        'alamat': pr.alamat_usaha,
        'deskripsi': pr.deskripsi_singkat,
        'logo': pr.logo_usaha.name if pr.logo_usaha else '',
    }


def message_doc(m):
    return {
        'jenis': m.jenis,
        'nama': m.nama,
        'email': m.email,
        'whatsapp': normalize_wa(m.no_wa),
        'subjek': m.subjek,
        'pesan': m.pesan,
        'sudah_dibaca': m.is_read,
        'username': m.user.username if m.user_id else None,
        'dibuat': m.created_at,
    }


def article_doc(a):
    return {
        'judul': a.title,
        'kategori': a.category,
        'ringkasan': a.summary,
        'isi': a.content,
        'thumbnail': a.thumbnail.name if a.thumbnail else '',
        'penulis': a.author,
        'dibuat': a.created_at,
    }
