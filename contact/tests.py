from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import ContactMessage

VALID = {
    'jenis': 'konsultasi', 'nama': 'Budi', 'email': 'budi@example.com',
    'no_wa': '0812-3456-7890', 'subjek': 'Cara foto produk', 'pesan': 'Mohon saran.',
}


class ContactTests(TestCase):
    def test_form_page_open_to_anonymous(self):
        self.assertEqual(self.client.get(reverse('contact')).status_code, 200)

    def test_preselect_jenis_from_query(self):
        r = self.client.get(reverse('contact'), {'jenis': 'konsultasi'})
        self.assertEqual(r.context['form'].initial['jenis'], 'konsultasi')

    def test_anonymous_submit_saves_and_normalizes_wa(self):
        r = self.client.post(reverse('contact'), VALID, follow=True)
        self.assertContains(r, 'Pesan Anda sudah terkirim')
        m = ContactMessage.objects.get()
        self.assertEqual(m.no_wa, '6281234567890')
        self.assertIsNone(m.user)
        self.assertFalse(m.is_read)

    def test_invalid_wa_rejected(self):
        r = self.client.post(reverse('contact'), {**VALID, 'no_wa': 'abc'})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_wa_is_optional(self):
        self.client.post(reverse('contact'), {**VALID, 'no_wa': ''})
        self.assertEqual(ContactMessage.objects.get().no_wa, '')

    def test_logged_in_user_is_linked_and_prefilled(self):
        u = User.objects.create_user('sari', password='x', email='sari@example.com')
        self.client.force_login(u)
        form = self.client.get(reverse('contact')).context['form']
        self.assertEqual(form.initial['email'], 'sari@example.com')
        self.client.post(reverse('contact'), VALID)
        self.assertEqual(ContactMessage.objects.get().user, u)

    def test_admin_can_list_messages(self):
        ContactMessage.objects.create(nama='A', email='a@x.id', subjek='s', pesan='p')
        admin = User.objects.create_superuser('root', 'r@x.id', 'pw')
        self.client.force_login(admin)
        self.assertEqual(self.client.get(reverse('admin:contact_contactmessage_changelist')).status_code, 200)
