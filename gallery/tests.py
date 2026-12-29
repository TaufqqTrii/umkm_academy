import shutil
import tempfile

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse

from core.tests import make_image
from .models import Product

TMP_MEDIA = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=TMP_MEDIA)
class GalleryTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user('pemilik', password='x')
        cls.other = User.objects.create_user('lain', password='x')
        cls.staff = User.objects.create_user('admin1', password='x', is_staff=True)

        def mk(name, cat, price, status='approved', owner=None, usaha='Usaha A'):
            return Product.objects.create(
                name=name, umkm_name=usaha, category=cat, price=price, description='d',
                image=make_image(), whatsapp='081234567890', status=status, owner=owner,
            )
        cls.risol = mk('Risol', 'kuliner', 5000)
        cls.celana = mk('Celana', 'fashion', 100000, usaha='Rani Fashion')
        cls.pending = mk('Rahasia', 'kuliner', 1, status='pending', owner=cls.owner)

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TMP_MEDIA, ignore_errors=True)

    def names(self, resp):
        return [p.name for p in resp.context['products']]

    def test_list_hides_unapproved(self):
        r = self.client.get(reverse('gallery_list'))
        self.assertEqual(r.status_code, 200)
        self.assertCountEqual(self.names(r), ['Risol', 'Celana'])

    def test_category_filter(self):
        r = self.client.get(reverse('gallery_list'), {'category': 'fashion'})
        self.assertEqual(self.names(r), ['Celana'])

    def test_invalid_category_ignored(self):
        r = self.client.get(reverse('gallery_list'), {'category': 'ngawur'})
        self.assertEqual(len(self.names(r)), 2)
        self.assertEqual(r.context['selected_category'], '')

    def test_search_by_product_or_business(self):
        self.assertEqual(self.names(self.client.get(reverse('gallery_list'), {'q': 'risol'})), ['Risol'])
        self.assertEqual(self.names(self.client.get(reverse('gallery_list'), {'q': 'rani'})), ['Celana'])

    def test_sorting(self):
        r = self.client.get(reverse('gallery_list'), {'sort': 'termahal'})
        self.assertEqual(self.names(r), ['Celana', 'Risol'])
        r = self.client.get(reverse('gallery_list'), {'sort': 'termurah'})
        self.assertEqual(self.names(r), ['Risol', 'Celana'])

    def test_detail_public_and_whatsapp_link(self):
        r = self.client.get(reverse('product_detail', args=[self.risol.pk]))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'https://wa.me/6281234567890?text=')

    def test_pending_detail_access(self):
        url = reverse('product_detail', args=[self.pending.pk])
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.force_login(self.owner)
        self.assertEqual(self.client.get(url).status_code, 200)
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_admin_approve_action(self):
        admin = User.objects.create_superuser('root', 'r@x.id', 'pw')
        self.client.force_login(admin)
        r = self.client.post(reverse('admin:gallery_product_changelist'), {
            'action': 'approve_products', '_selected_action': [self.pending.pk],
        }, follow=True)
        self.assertEqual(r.status_code, 200)
        self.pending.refresh_from_db()
        self.assertEqual(self.pending.status, 'approved')

    def test_admin_reject_action(self):
        admin = User.objects.create_superuser('root', 'r@x.id', 'pw')
        self.client.force_login(admin)
        self.client.post(reverse('admin:gallery_product_changelist'), {
            'action': 'reject_products', '_selected_action': [self.risol.pk],
        })
        self.risol.refresh_from_db()
        self.assertEqual(self.risol.status, 'rejected')
        self.assertNotIn(self.risol, Product.objects.published())
