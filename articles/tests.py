from django.test import TestCase
from django.urls import reverse

from .models import Article


class ArticleTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.a = Article.objects.create(title='Cara Foto Produk', category='pemasaran', summary='tips foto', content='isi')
        cls.b = Article.objects.create(title='Catat Kas Harian', category='keuangan', summary='pembukuan', content='isi')

    def test_home_shows_latest_articles(self):  # UC1
        r = self.client.get(reverse('home'))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Cara Foto Produk')
        self.assertContains(r, reverse('contact'))

    def test_search_and_filter(self):
        r = self.client.get(reverse('article_list'), {'q': 'kas'})
        self.assertEqual(list(r.context['articles']), [self.b])
        r = self.client.get(reverse('article_list'), {'category': 'pemasaran'})
        self.assertEqual(list(r.context['articles']), [self.a])

    def test_detail(self):
        self.assertEqual(self.client.get(reverse('article_detail', args=[self.a.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse('article_detail', args=[999])).status_code, 404)
