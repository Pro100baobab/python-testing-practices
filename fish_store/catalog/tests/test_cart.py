from django.test import TestCase
from django.contrib.auth.models import User, Group
from catalog.models import Kind, FishProduct, Cart, CartItem, Order
from django.urls import reverse


class CartAndOrderTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.kind, _ = Kind.objects.get_or_create(
            name='Salmon_Cart',
            defaults={'slug': 'salmon_cart'}
        )
        cls.product = FishProduct.objects.create(
            name='Salmon Fillet', kind=cls.kind, is_fresh=True,
            weight_grams=1000, price_per_kg=100,
            small_wholesale_min_kg=5, small_wholesale_price_per_kg=90,
            large_wholesale_min_kg=10, large_wholesale_price_per_kg=80
        )
        cls.sales_group, _ = Group.objects.get_or_create(name='sales_manager')
        cls.manager1 = User.objects.create_user(username='m1', password='pass')
        cls.manager1.groups.add(cls.sales_group)
        cls.manager2 = User.objects.create_user(username='m2', password='pass')
        cls.manager2.groups.add(cls.sales_group)

    def test_price_for_quantity(self):
        # Розница
        self.assertEqual(self.product.get_price_for_quantity(3), 100)
        # Мелкий опт
        self.assertEqual(self.product.get_price_for_quantity(5), 90)
        self.assertEqual(self.product.get_price_for_quantity(7), 90)
        # Крупный опт
        self.assertEqual(self.product.get_price_for_quantity(10), 80)
        self.assertEqual(self.product.get_price_for_quantity(15), 80)

    def test_cart_item_subtotal(self):
        cart = Cart.objects.create(user=self.manager1)
        item = CartItem.objects.create(
            cart=cart, product=self.product, quantity_kg=6)
        # 6 кг * 90 руб/кг = 540
        self.assertAlmostEqual(item.subtotal(), 540.0)

    def test_cart_total_with_discount(self):
        cart = Cart.objects.create(user=self.manager1)
        # Добавляем 60 кг по 80 руб = 4800, скидка не применяется (менее 5000)
        CartItem.objects.create(
            cart=cart, product=self.product, quantity_kg=60)
        self.assertAlmostEqual(cart.total_price(), 4800.0)
        # Добавляем ещё 10 кг по 80 руб = +800, итого 5600, скидка 5% = 5320
        CartItem.objects.create(
            cart=cart, product=self.product, quantity_kg=10)
        self.assertAlmostEqual(cart.total_price(), 5320.0)
        # Если сумма >10000, скидка 10%
        cart.items.all().delete()
        CartItem.objects.create(
            cart=cart, product=self.product, quantity_kg=150)  # 150*80=12000
        self.assertAlmostEqual(
            cart.total_price(), 10800.0)  # 12000 * 0.9 = 10800

    def test_order_creation_and_protection(self):
        cart = Cart.objects.create(user=self.manager1)
        CartItem.objects.create(
            cart=cart, product=self.product, quantity_kg=10)
        order = Order.objects.create(cart=cart, created_by=self.manager1)
        self.assertEqual(order.created_by, self.manager1)
        self.assertTrue(order.can_be_edited_by(self.manager1))
        self.assertFalse(order.can_be_edited_by(self.manager2))
        self.assertTrue(order.can_be_edited_by(
            User.objects.create_superuser('admin2', 'a@a.com', 'pass')))

    def test_cart_status_after_checkout(self):
        # Логинимся как менеджер, чтобы иметь доступ к checkout
        self.client.login(username='m1', password='pass')
        cart = Cart.objects.create(user=self.manager1)
        CartItem.objects.create(
            cart=cart, product=self.product, quantity_kg=2)
        # Вызываем представление оформления заказа
        response = self.client.post(reverse('catalog:checkout'))
        # Должен быть редирект на страницу деталей заказа
        self.assertEqual(response.status_code, 302)
        # Обновляем объект корзины из базы данных
        cart.refresh_from_db()
        self.assertEqual(cart.status, 'ordered')
        # Проверяем, что новая активная корзина создалась (при обращении)
        new_cart, created = Cart.objects.get_or_create(
            user=self.manager1, status='active')
        self.assertTrue(created)
        self.assertNotEqual(new_cart, cart)

    def test_can_edit_cart_only_by_owner(self):
        cart1 = Cart.objects.create(user=self.manager1)
        cart2 = Cart.objects.create(user=self.manager2)
        self.assertTrue(cart1.can_be_edited_by(self.manager1))
        self.assertFalse(cart1.can_be_edited_by(self.manager2))
        self.assertTrue(cart2.can_be_edited_by(self.manager2))
