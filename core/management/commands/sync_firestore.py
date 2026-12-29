import json
from itertools import islice

from django.core.management.base import BaseCommand, CommandError

from articles.models import Article
from accounts.models import UMKMProfile
from contact.models import ContactMessage
from core import serializers as s
from core.firebase import get_firestore_client
from gallery.models import Product

SOURCES = {
    'products': (lambda: Product.objects.select_related('owner'), s.product_doc),
    'profiles': (lambda: UMKMProfile.objects.select_related('user'), s.profile_doc),
    'messages': (lambda: ContactMessage.objects.select_related('user'), s.message_doc),
    'articles': (lambda: Article.objects.all(), s.article_doc),
}


def chunks(iterable, size):
    it = iter(iterable)
    while batch := list(islice(it, size)):
        yield batch


class Command(BaseCommand):
    help = 'Salin data SQLite/Django ke Firestore (upsert). Gunakan --dry-run untuk uji tanpa koneksi.'

    def add_arguments(self, parser):
        parser.add_argument('--only', nargs='+', choices=list(SOURCES), default=list(SOURCES))
        parser.add_argument('--dry-run', action='store_true',
                            help='Cetak dokumen yang akan dikirim, tanpa menghubungi Firebase.')

    def handle(self, *args, **opts):
        client = None if opts['dry_run'] else self._client()
        for name in opts['only']:
            queryset_fn, to_doc = SOURCES[name]
            collection = s.COLLECTIONS[name]
            rows = [(str(obj.pk), to_doc(obj)) for obj in queryset_fn()]

            if opts['dry_run']:
                for doc_id, doc in rows:
                    self.stdout.write(f'{collection}/{doc_id} ' + json.dumps(doc, default=str, ensure_ascii=False))
            else:
                for batch in chunks(rows, 400):  # batas Firestore: 500 operasi/batch
                    wb = client.batch()
                    for doc_id, doc in batch:
                        wb.set(client.collection(collection).document(doc_id), doc, merge=True)
                    wb.commit()
            self.stdout.write(self.style.SUCCESS(f'{collection}: {len(rows)} dokumen'))

    def _client(self):
        try:
            return get_firestore_client()
        except Exception as exc:
            raise CommandError(str(exc))
