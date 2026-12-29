import shutil
import tempfile

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse

from core.tests import make_image
from gallery.models import Product

TMP_MEDIA = tempfile.mkdtemp()

REG = {
    'username': 'ridho', 'email': 'ridho@example.com',
    'password1': 'Sandi-Kuat-123', 'password2': 'Sandi-Kuat-123',
    'nama_usaha': 'Ridho Risol', 'kategori_usaha': 'Kuliner',
    'nomor_wa': '0838-4352-1621', 'alamat_usaha': 'Medan',
}

PRODUCT = {'name': 'Risol Mayo', 'category': 'kuliner', 'price': 5000, 'description': 'Enak'}


@override_settings(MEDIA_ROOT=TMP_MEDIA)
class AccountTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TMP_MEDIA, ignore_errors=True)

    def register(self, **over):
        data = {**REG, **over}
        data['logo_usaha'] = make_image('logo.jpg')
        return self.client.post(reverse('register'), data)

    # UC6
    def test_register_creates_profile_and_logs_in(self):
        r = self.register()
        self.assertRedirects(r, reverse('dashboard'))
        u = User.objects.get(username='ridho')
        self.assertEqual(u.umkm_profile.nama_usaha, 'Ridho Risol')
        self.assertEqual(u.umkm_profile.nomor_wa, '6283843521621')
        self.assertTrue(u.umkm_profile.logo_usaha)
        self.assertEqual(int(self.client.session['_auth_user_id']), u.pk)

    def test_register_rejects_bad_wa_and_duplicate_email(self):
        self.assertEqual(self.register(nomor_wa='xyz').status_code, 200)
        self.assertFalse(User.objects.filter(username='ridho').exists())
        self.register()
        self.client.logout()
        r = self.register(username='lain')
        self.assertEqual(r.status_code, 200)
        self.assertFalse(User.objects.filter(username='lain').exists())

    # UC7
    def test_login_logout_flow(self):
        User.objects.create_user('sari', password='rahasia-123')
        r = self.client.post(reverse('login'), {'username': 'sari', 'password': 'rahasia-123'})
        self.assertRedirects(r, reverse('dashboard'))
        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)  # GET tidak boleh logout
        self.assertIn('_auth_user_id', self.client.session)
        self.client.post(reverse('logout'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_wrong_password_shows_error(self):
        User.objects.create_user('sari', password='rahasia-123')
        r = self.client.post(reverse('login'), {'username': 'sari', 'password': 'salah'})
        self.assertEqual(r.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_login_next_and_open_redirect_blocked(self):
        User.objects.create_user('sari', password='rahasia-123')
        creds = {'username': 'sari', 'password': 'rahasia-123'}
        r = self.client.post(reverse('login'), {**creds, 'next': reverse('contact')})
        self.assertRedirects(r, reverse('contact'))
        self.client.post(reverse('logout'))
        r = self.client.post(reverse('login'), {**creds, 'next': 'https://evil.example/'})
        self.assertRedirects(r, reverse('dashboard'))

    def test_dashboard_requires_login(self):
        r = self.client.get(reverse('dashboard'))
        self.assertRedirects(r, f"{reverse('login')}?next={reverse('dashboard')}")

    # UC8
    def test_update_profile(self):
        self.register()
        r = self.client.post(reverse('dashboard'), {
            'update_profile': '1',
            'username': 'ridho', 'first_name': 'Ridho', 'last_name': '', 'email': 'ridho@example.com',
            'nama_usaha': 'Ridho Risol Jaya', 'kategori_usaha': 'Kuliner',
            'nomor_wa': '081200000000', 'alamat_usaha': 'Medan', 'deskripsi_singkat': 'baru',
            'logo_usaha': make_image('logo2.jpg'),
        })
        self.assertRedirects(r, reverse('dashboard'))
        p = User.objects.get(username='ridho').umkm_profile
        self.assertEqual((p.nama_usaha, p.nomor_wa), ('Ridho Risol Jaya', '6281200000000'))

    # UC9 + UC10
    def test_upload_waits_for_approval_by_default(self):
        self.register()
        r = self.client.post(reverse('dashboard'), {**PRODUCT, 'add_product': '1', 'image': make_image()})
        self.assertRedirects(r, reverse('dashboard'))
        p = Product.objects.get()
        self.assertEqual(p.status, 'pending')
        self.assertEqual(p.owner.username, 'ridho')
        self.assertEqual((p.umkm_name, p.whatsapp), ('Ridho Risol', '6283843521621'))
        self.assertEqual(Product.objects.published().count(), 0)
        self.assertContains(self.client.get(reverse('dashboard')), 'Menunggu moderasi')

    @override_settings(GALLERY_REQUIRE_APPROVAL=False)
    def test_upload_goes_live_when_approval_disabled(self):
        self.register()
        self.client.post(reverse('dashboard'), {**PRODUCT, 'add_product': '1', 'image': make_image()})
        self.assertEqual(Product.objects.published().count(), 1)

    def test_upload_requires_image_and_whatsapp(self):
        self.register()
        r = self.client.post(reverse('dashboard'), {**PRODUCT, 'add_product': '1'})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Product.objects.count(), 0)

    def test_users_only_see_own_products(self):
        self.register()
        self.client.post(reverse('dashboard'), {**PRODUCT, 'add_product': '1', 'image': make_image()})
        self.client.post(reverse('logout'))
        User.objects.create_user('lain', password='x')
        self.client.login(username='lain', password='x')
        self.assertEqual(self.client.get(reverse('dashboard')).context['my_products'].count(), 0)
