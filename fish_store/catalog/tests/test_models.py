from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from catalog.models import Kind, FishProduct


class KindModelTest(TestCase):
    """Тесты для модели Kind"""

    def setUp(self):
        """Создаём тестовые данные перед каждым тестом"""
        self.kind = Kind.objects.create(name='TestSalmon')

    def test_kind_creation(self):
        """Проверка создания вида"""
        self.assertEqual(self.kind.name, 'TestSalmon')
        self.assertIsNotNone(self.kind.slug)
        self.assertEqual(self.kind.slug, 'testsalmon')

    def test_kind_name_unique(self):
        """Валидация уникальности названия вида (поле)"""
        with self.assertRaises(IntegrityError):
            Kind.objects.create(name='TestSalmon')

    def test_kind_str_method(self):
        self.assertEqual(str(self.kind), 'TestSalmon')


class FishProductModelTest(TestCase):
    """Тесты для модели FishProduct"""

    @classmethod
    def setUpTestData(cls):
        """Используем setUpTestData для данных,
        общих для всех тестов (практика)"""
        cls.kind = Kind.objects.create(name='TestCod')
        cls.product = FishProduct.objects.create(
            name='Test Cod',
            kind=cls.kind,
            is_fresh=True,
            weight_grams=1200,
            price_per_kg=800,
            country='Norway',
            quality_rating=4
        )

    # 1. Валидация положительного числа (вес, цена)
    def test_positive_weight_validation(self):
        product = FishProduct(
            name='Invalid Weight',
            kind=self.kind,
            is_fresh=True,
            weight_grams=-500,
            price_per_kg=100
        )
        with self.assertRaises(ValidationError):
            product.full_clean()

    def test_positive_price_validation(self):
        product = FishProduct(
            name='Invalid Price',
            kind=self.kind,
            is_fresh=True,
            weight_grams=1000,
            price_per_kg=-50
        )
        with self.assertRaises(ValidationError):
            product.full_clean()

    # 2. Валидация уникальности (для Kind уже проверена,
    # для FishProduct уникальность не требуется)
    # Но проверим, что название может повторяться (не уникально)
    def test_name_not_unique(self):
        another = FishProduct(
            name='Test Cod',
            kind=self.kind,
            is_fresh=False,
            weight_grams=500,
            price_per_kg=300
        )
        # Не должно быть исключения
        another.full_clean()
        another.save()
        self.assertEqual(FishProduct.objects.filter(
            name='Test Cod').count(), 2)

    # 3. on_delete=PROTECT для связи с Kind
    def test_on_delete_protect(self):
        with self.assertRaises(IntegrityError):
            self.kind.delete()

    # 4. Вычисляемое свойство total_price
    def test_total_price_property(self):
        # 1200 г = 1.2 кг * 800 = 960
        self.assertAlmostEqual(
            self.product.total_price, 960.0)

    # 5. Второе вычисляемое свойство is_expensive
    def test_is_expensive_property(self):
        self.assertFalse(self.product.is_expensive)  # 960 <= 2000
        expensive = FishProduct.objects.create(
            name='Expensive',
            kind=self.kind,
            is_fresh=True,
            weight_grams=3000,
            price_per_kg=1000
        )
        self.assertTrue(expensive.is_expensive)  # 3000 руб > 2000

    # 6. Менеджер by_kind()
    def test_manager_by_kind(self):
        salmon_kind = Kind.objects.create(name='TestSalmonForManager')
        salmon_product = FishProduct.objects.create(
            name='Salmon Fillet',
            kind=salmon_kind,
            is_fresh=True,
            weight_grams=500,
            price_per_kg=1200
        )
        result = FishProduct.by_kind_manager.by_kind(
            'TestSalmonForManager')
        self.assertIn(salmon_product, result)
        # self.product имеет вид TestCod
        self.assertNotIn(self.product, result)

    # 7. Второй менеджер heavy (вес > 5 кг = 5000 г)
    def test_manager_heavy(self):
        heavy_product = FishProduct.objects.create(
            name='Heavy Tuna',
            kind=self.kind,
            is_fresh=True,
            weight_grams=6000,
            price_per_kg=700
        )
        light_product = FishProduct.objects.create(
            name='Light Anchovy',
            kind=self.kind,
            is_fresh=True,
            weight_grams=300,
            price_per_kg=1500
        )
        heavy_queryset = FishProduct.heavy.all()
        self.assertIn(heavy_product, heavy_queryset)
        self.assertNotIn(light_product, heavy_queryset)
        self.assertNotIn(self.product, heavy_queryset)  # 1200 г < 5000

    # 8. CheckConstraint на уровне БД (положительные вес и цена)
    def test_check_constraint(self):
        # Создаём корректный объект
        obj = FishProduct.objects.create(
            name='Test Constraint',
            kind=self.kind,
            is_fresh=True,
            weight_grams=1000,
            price_per_kg=500
        )
        # Пытаемся установить отрицательный вес через update (минуя save)
        # Проверяем constraint на отрицательный вес
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                FishProduct.objects.filter(
                    pk=obj.pk).update(weight_grams=-100)
        # Проверяем constraint на отрицательную цену

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                FishProduct.objects.filter(
                    pk=obj.pk).update(price_per_kg=-200)

    # Дополнительно: проверка работы clean()
    def test_total_price_validation_in_clean(self):
        product = FishProduct(
            name='Too Expensive',
            kind=self.kind,
            is_fresh=True,
            weight_grams=10000,   # 10 кг
            price_per_kg=100000   # общая стоимость 1 000 000 руб (максимум)
        )
        # При цене 100001 руб/кг общая стоимость
        # превысит MAX_TOTAL_PRICE = 1_000_000
        product.price_per_kg = 100001
        with self.assertRaises(ValidationError):
            product.full_clean()
