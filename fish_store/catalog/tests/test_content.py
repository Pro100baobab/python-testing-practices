from django.test import TestCase
from django.urls import reverse
from catalog.models import FishProduct, Kind


class ContentTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        Kind.objects.all().delete()
        cls.kind1 = Kind.objects.create(name='ContentSalmon')
        cls.kind2 = Kind.objects.create(name='ContentCod')
        cls.products = [
            FishProduct.objects.create(
                name='B', kind=cls.kind2, is_fresh=True,
                weight_grams=2000, price_per_kg=50, quality_rating=5
            ),
            FishProduct.objects.create(
                name='C', kind=cls.kind1, is_fresh=False,
                weight_grams=100, price_per_kg=200, quality_rating=None
            ),
            FishProduct.objects.create(
                name='A', kind=cls.kind1, is_fresh=True,
                weight_grams=500, price_per_kg=100, quality_rating=3
            ),
        ]

    # Шаблоны и контекст
    def test_list_template(self):
        response = self.client.get(reverse('catalog:product_list'))
        self.assertTemplateUsed(response, 'catalog/product_list.html')

    def test_list_context_contains_products_and_kinds(self):
        response = self.client.get(reverse('catalog:product_list'))
        self.assertIn('products', response.context)
        self.assertIn('kinds', response.context)
        self.assertEqual(len(response.context['products']), 3)
        self.assertEqual(len(response.context['kinds']), 2)

    # Фильтрация
    def test_filter_by_type(self):
        response = self.client.get(
            reverse('catalog:product_list'), {'type': self.kind1.id})
        products = response.context['products']
        self.assertEqual(products.count(), 2)
        for p in products:
            self.assertEqual(p.kind, self.kind1)

    # Сортировка
    def test_sort_by_name_asc(self):
        response = self.client.get(
            reverse('catalog:product_list'),
            {'sort': 'name', 'direction': 'asc'})
        names = [p.name for p in response.context['products']]
        self.assertEqual(names, ['A', 'B', 'C'])

    def test_sort_by_price_desc(self):
        response = self.client.get(reverse(
            'catalog:product_list'),
            {'sort': 'price_per_kg', 'direction': 'desc'})
        prices = [p.price_per_kg for p in response.context['products']]
        self.assertEqual(prices, [200, 100, 50])

    def test_sort_by_quality_rating(self):
        response = self.client.get(reverse('catalog:product_list'),
                                   {'sort': 'quality_rating', 'direction': 'desc'})
        ratings = [p.quality_rating for p in response.context['products'] if p.quality_rating is not None]
        # Проверяем, что числовые значения идут в порядке убывания
        self.assertEqual(ratings, sorted(ratings, reverse=True))

    def test_sort_by_kind_name(self):
        response = self.client.get(reverse(
            'catalog:product_list'),
            {'sort': 'kind__name', 'direction': 'asc'})
        kinds = [p.kind.name for p in response.context['products']]
        self.assertEqual(kinds,
                         ['ContentCod',
                          'ContentSalmon',
                          'ContentSalmon'])

    # Комбинация
    def test_filter_and_sort(self):
        response = self.client.get(reverse(
            'catalog:product_list'),
            {'type': self.kind1.id, 'sort': 'price_per_kg'})
        products = response.context['products']
        self.assertEqual(products.count(), 2)
        prices = [p.price_per_kg for p in products]
        self.assertEqual(prices, [100, 200])  # ASC по умолчанию

    # Пустой список
    def test_empty_list(self):
        FishProduct.objects.all().delete()
        response = self.client.get(reverse('catalog:product_list'))
        self.assertEqual(len(response.context['products']), 0)
        self.assertContains(response, 'Товаров пока нет.')

    # Детальная страница
    def test_detail_template_and_context(self):
        response = self.client.get(reverse(
            'catalog:product_detail',
            args=[self.products[0].pk]))
        self.assertTemplateUsed(
            response,
            'catalog/product_detail.html')
        self.assertEqual(response.context['product'], self.products[0])

    def test_detail_contains_name(self):
        response = self.client.get(reverse(
            'catalog:product_detail',
            args=[self.products[0].pk]))
        self.assertContains(response, self.products[0].name)

    # About
    def test_about_template_and_content(self):
        response = self.client.get(reverse('catalog:about'))
        self.assertTemplateUsed(
            response, 'catalog/about.html')
        self.assertContains(response, 'О нашем каталоге')
