from django.db import models
from django.core.validators import (
    MinValueValidator, MaxValueValidator, RegexValidator)
from django.core.exceptions import ValidationError
from django.template.defaultfilters import slugify
from django.conf import settings

MAX_TOTAL_PRICE = 1_000_000


class HeavyManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(weight_grams__gt=5000)


class ByKindManager(models.Manager):
    def by_kind(self, kind_name):
        return self.filter(kind__name=kind_name)


class Kind(models.Model):
    name = models.CharField(
        max_length=20,
        unique=True,
        verbose_name='Название вида',
        validators=[RegexValidator(
            regex=r'^[a-zA-Zа-яА-Я\s\-]+$',
            message='Только буквы, пробелы и дефисы')]
    )

    slug = models.SlugField(unique=True, blank=True,
                            null=True, verbose_name='Слаг')

    class Meta:
        verbose_name = 'Вид рыбы'
        verbose_name_plural = 'Виды рыбы'

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class FishProduct(models.Model):
    name = models.CharField(
        max_length=100,
        verbose_name='Название',
        validators=[
            RegexValidator(
                regex=r'^[\w\s\-]+$',
                message='Только буквы, цифры, пробелы и дефисы'
            )
        ]
    )

    is_fresh = models.BooleanField(verbose_name='Свежая')
    weight_grams = models.FloatField(
        verbose_name='Вес (граммы)',
        validators=[
            MinValueValidator(0, message='Вес должен быть больше 0'),
            MaxValueValidator(500000,
                              message='Вес не может превышать 500 кг')
        ]
    )
    price_per_kg = models.FloatField(
        verbose_name='Цена за кг',
        validators=[
            MinValueValidator(0, message='Цена должна быть больше 0'),
            MaxValueValidator(10000,
                              message='Цена не может превышать 10000 руб/кг')
        ]
    )
    country = models.CharField(
        max_length=100, blank=True, null=True,
        verbose_name='Страна происхождения',
        validators=[
            RegexValidator(
                regex=r'^[A-Za-zА-Яа-я\s\-]+$',
                message='Только буквы, пробелы и дефисы'
            )
        ]
    )
    quality_rating = models.IntegerField(
        blank=True, null=True,
        verbose_name='Оценка качества',
        validators=[
            MinValueValidator(1, message='Оценка от 1 до 5'),
            MaxValueValidator(5, message='Оценка от 1 до 5')
        ]
    )

    kind = models.ForeignKey(
        Kind, on_delete=models.PROTECT, verbose_name='Вид')

    objects = models.Manager()  # стандартный менеджер
    heavy = HeavyManager()  # менеджер для тяжёлых товаров (>5 кг)
    by_kind_manager = ByKindManager()  # менеджер с методом by_kind

    class Meta:
        verbose_name = 'Рыбный товар'
        verbose_name_plural = 'Рыбные товары'
        constraints = [
            models.CheckConstraint(
                check=models.Q(weight_grams__gt=0) & models.Q(
                    price_per_kg__gt=0),
                name='positive_weight_and_price'
            )
        ]

    def __str__(self):
        return self.name

    @property
    def total_price(self):
        """Общая стоимость = (вес в кг) * цена за кг"""
        return (self.weight_grams / 1000.0) * self.price_per_kg

    @property
    def is_expensive(self):
        """Второе вычисляемое свойство: товар дороже 2000 руб."""
        return self.total_price > 2000

    def clean(self):
        # Дополнительная валидация общей стоимости
        if self.total_price <= 0:
            raise ValidationError('Общая стоимость должна быть положительной')
        if self.total_price > MAX_TOTAL_PRICE:
            raise ValidationError(
                f'Общая стоимость не может превышать {MAX_TOTAL_PRICE} руб.')

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    # Оптовые цены
    small_wholesale_min_kg = models.FloatField(
        verbose_name='Мин. кг для мелкого опта',
        default=0,
        validators=[MinValueValidator(0)]
    )
    small_wholesale_price_per_kg = models.FloatField(
        verbose_name='Цена за кг (мелкий опт)',
        blank=True, null=True,
        validators=[MinValueValidator(0)]
    )
    large_wholesale_min_kg = models.FloatField(
        verbose_name='Мин. кг для крупного опта',
        default=0,
        validators=[MinValueValidator(0)]
    )
    large_wholesale_price_per_kg = models.FloatField(
        verbose_name='Цена за кг (крупный опт)',
        blank=True, null=True,
        validators=[MinValueValidator(0)]
    )

    def get_price_for_quantity(self, quantity_kg):
        """
        Возвращает цену за кг в зависимости от заказанного количества.
        Если количество больше или равно
        large_wholesale_min_kg и установлена цена,
        то large, иначе если >= small_wholesale_min_kg – small,
        иначе базовая цена.
        """
        if (self.large_wholesale_min_kg
                and quantity_kg >= self.large_wholesale_min_kg
                and self.large_wholesale_price_per_kg is not None):
            return self.large_wholesale_price_per_kg
        if (self.small_wholesale_min_kg
                and quantity_kg >= self.small_wholesale_min_kg
                and self.small_wholesale_price_per_kg is not None):
            return self.small_wholesale_price_per_kg
        return self.price_per_kg


class Cart(models.Model):
    STATUS_CHOICES = (
        ('active', 'Активна'),
        ('ordered', 'Оформлена'),
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name='Менеджер')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    status = models.CharField(
        max_length=10, choices=STATUS_CHOICES, default='active')

    def total_price(self):
        """
        Общая стоимость корзины
        с учётом оптовых цен и дополнительной скидки
        """
        total = sum(item.subtotal() for item in self.items.all())
        if total > 10000:
            total *= 0.9  # 10% скидка
        elif total > 5000:
            total *= 0.95  # 5% скидка
        return total

    def can_be_edited_by(self, user):
        return user == self.user or user.is_superuser


class CartItem(models.Model):
    cart = models.ForeignKey(
        Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(FishProduct, on_delete=models.CASCADE)
    quantity_kg = models.FloatField(
        validators=[MinValueValidator(0.01), MaxValueValidator(1000)])

    def price_per_kg(self):
        return self.product.get_price_for_quantity(self.quantity_kg)

    def subtotal(self):
        return self.quantity_kg * self.price_per_kg()


class Order(models.Model):
    """Партия товара на отправку (создаётся из корзины)"""
    cart = models.OneToOneField(
        Cart, on_delete=models.PROTECT, verbose_name='Корзина')
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)
    shipped = models.BooleanField(default=False)

    def can_be_edited_by(self, user):
        return user == self.created_by or user.is_superuser
