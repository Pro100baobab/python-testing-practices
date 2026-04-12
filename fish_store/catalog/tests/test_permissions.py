from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User, Group
from catalog.models import FishProduct, Kind


class PermissionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.kind, _ = Kind.objects.get_or_create(
            name='Salmon_Perm',
            defaults={'slug': 'salmon_perm'}
        )
        cls.product = FishProduct.objects.create(
            name='Test Fish', kind=cls.kind, is_fresh=True,
            weight_grams=1000, price_per_kg=500
        )
        # Группы
        cls.merchandiser_group, _ = Group.objects.get_or_create(
            name='merchandiser')
        cls.sales_group, _ = Group.objects.get_or_create(
            name='sales_manager')
        # Пользователи
        cls.guest = User.objects.create_user(
            username='guest', password='pass')
        cls.merchandiser = User.objects.create_user(
            username='merch', password='pass')
        cls.merchandiser.groups.add(cls.merchandiser_group)
        cls.sales = User.objects.create_user(
            username='sales', password='pass')
        cls.sales.groups.add(cls.sales_group)
        cls.admin = User.objects.create_superuser(
            username='admin', password='pass')

    # Гость
    def test_guest_can_view_list(self):
        self.client.logout()
        response = self.client.get(reverse('catalog:product_list'))
        self.assertEqual(response.status_code, 200)

    def test_guest_cannot_create_product(self):
        self.client.logout()
        response = self.client.get(reverse('catalog:product_create'))
        # редирект на логин
        self.assertEqual(response.status_code, 302)

    def test_guest_cannot_edit_product(self):
        self.client.logout()
        response = self.client.get(reverse(
            'catalog:product_edit', args=[self.product.pk]))
        self.assertEqual(response.status_code, 302)

    def test_guest_cannot_delete_product(self):
        self.client.logout()
        response = self.client.get(reverse(
            'catalog:product_delete', args=[self.product.pk]))
        self.assertEqual(response.status_code, 302)

    def test_guest_cannot_use_cart(self):
        self.client.logout()
        response = self.client.get(reverse('catalog:cart'))
        self.assertEqual(response.status_code, 302)  # редирект на логин

    # Товаровед
    def test_merchandiser_can_create_product(self):
        self.client.login(username='merch', password='pass')
        response = self.client.get(reverse('catalog:product_create'))
        self.assertEqual(response.status_code, 200)

    def test_merchandiser_can_edit_product(self):
        self.client.login(username='merch', password='pass')
        response = self.client.get(reverse(
            'catalog:product_edit', args=[self.product.pk]))
        self.assertEqual(response.status_code, 200)

    def test_merchandiser_can_delete_product(self):
        self.client.login(username='merch', password='pass')
        response = self.client.get(reverse(
            'catalog:product_delete', args=[self.product.pk]))
        self.assertEqual(response.status_code, 200)

    def test_merchandiser_cannot_use_cart(self):
        self.client.login(username='merch', password='pass')
        response = self.client.get(reverse('catalog:cart'))
        self.assertEqual(response.status_code, 403)

    # Менеджер по продажам
    def test_sales_can_view_cart(self):
        self.client.login(username='sales', password='pass')
        response = self.client.get(reverse('catalog:cart'))
        self.assertEqual(response.status_code, 200)

    def test_sales_can_add_to_cart(self):
        self.client.login(username='sales', password='pass')
        response = self.client.post(reverse(
            'catalog:cart_add',
            args=[self.product.pk]),
            {'quantity': '2'})
        self.assertRedirects(response, reverse('catalog:cart'))

    def test_sales_cannot_create_product(self):
        self.client.login(username='sales', password='pass')
        response = self.client.get(reverse('catalog:product_create'))
        self.assertEqual(response.status_code, 403)

    def test_sales_cannot_edit_product(self):
        self.client.login(username='sales', password='pass')
        response = self.client.get(reverse(
            'catalog:product_edit', args=[self.product.pk]))
        self.assertEqual(response.status_code, 403)

    # Администратор
    def test_admin_can_create(self):
        self.client.login(username='admin', password='pass')
        # Создание
        response = self.client.get(reverse('catalog:product_create'))
        self.assertEqual(response.status_code, 200)
        # Редактирование
        response = self.client.get(reverse(
            'catalog:product_edit', args=[self.product.pk]))
        self.assertEqual(response.status_code, 200)
        # Корзина
        response = self.client.get(reverse('catalog:cart'))
        self.assertEqual(response.status_code, 200)
