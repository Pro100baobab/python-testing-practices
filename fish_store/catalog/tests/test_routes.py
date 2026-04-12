from django.test import TestCase
from django.urls import reverse
from catalog.models import FishProduct, Kind


class RoutesTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        Kind.objects.all().delete()
        cls.kind = Kind.objects.create(name='RoutesSalmon')
        cls.product = FishProduct.objects.create(
            name='Test', kind=cls.kind, is_fresh=True,
            weight_grams=1000, price_per_kg=500
        )

    def test_product_list_url(self):
        response = self.client.get(reverse('catalog:product_list'))
        self.assertEqual(response.status_code, 200)

    def test_product_detail_url(self):
        response = self.client.get(reverse(
            'catalog:product_detail', args=[self.product.pk]))
        self.assertEqual(response.status_code, 200)

    def test_about_url(self):
        response = self.client.get(reverse('catalog:about'))
        self.assertEqual(response.status_code, 200)

    def test_product_detail_404(self):
        response = self.client.get(reverse(
            'catalog:product_detail', args=[999]))
        self.assertEqual(response.status_code, 404)

    def test_reverse_product_list(self):
        self.assertEqual(reverse('catalog:product_list'), '/')

    def test_reverse_product_detail(self):
        self.assertEqual(reverse(
            'catalog:product_detail',
            args=[1]),
            '/product/1/')

    def test_reverse_about(self):
        self.assertEqual(reverse('catalog:about'), '/about/')
