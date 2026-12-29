import io
import json
import shutil
import tempfile
from io import BytesIO

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import SimpleTestCase, TestCase, override_settings
from PIL import Image

from core.utils import normalize_wa, validate_wa, wa_link
from gallery.models import Product

TMP_MEDIA = tempfile.mkdtemp()


def make_image(name='foto.jpg', size=(10, 10)):
    buf = BytesIO()
    Image.new('RGB', size, 'red').save(buf, 'JPEG')
    return SimpleUploadedFile(name, buf.getvalue(), content_type='image/jpeg')


class WhatsAppUtilTests(SimpleTestCase):
    def test_normalize(self):
        self.assertEqual(normalize_wa('0812-3456-7890'), '6281234567890')
        self.assertEqual(normalize_wa('+62 812 3456 7890'), '6281234567890')
        self.assertEqual(normalize_wa('6281234567890'), '6281234567890')
        self.assertEqual(normalize_wa('81234567890'), '6281234567890')
        self.assertEqual(normalize_wa(''), '')

    def test_validate_rejects_garbage(self):
        for bad in ['abc', '12', '+1 555 123 4567']:
            with self.assertRaises(ValidationError):
                validate_wa(bad)

    def test_wa_link_encodes_text(self):
        url = wa_link('0812345678901', 'Halo & selamat siang')
        self.assertTrue(url.startswith('https://wa.me/62812345678901?text='))
        self.assertIn('Halo%20%26%20selamat%20siang', url)


@override_settings(MEDIA_ROOT=TMP_MEDIA)
class SyncFirestoreDryRunTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TMP_MEDIA, ignore_errors=True)

    def test_dry_run_prints_documents_without_firebase(self):
        Product.objects.create(
            name='Risol', umkm_name='Ridho', price=5000, description='enak',
            image=make_image(), whatsapp='083843521621',
        )
        out = io.StringIO()
        call_command('sync_firestore', '--dry-run', '--only', 'products', stdout=out)
        text = out.getvalue()
        line = next(l for l in text.splitlines() if l.startswith('products/'))
        doc = json.loads(line.split(' ', 1)[1])
        self.assertEqual(doc['whatsapp'], '6283843521621')
        self.assertEqual(doc['status'], 'approved')
        self.assertIn('products: 1 dokumen', text)

    def test_real_sync_fails_clearly_when_firebase_disabled(self):
        from django.core.management.base import CommandError
        with self.assertRaises(CommandError):
            call_command('sync_firestore', '--only', 'products')
