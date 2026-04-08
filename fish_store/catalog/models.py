from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator, RegexValidator
from django.core.exceptions import ValidationError
from django.template.defaultfilters import slugify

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
        validators=[RegexValidator(regex=r'^[a-zA-Zа-яА-Я\s\-]+$', message='Только буквы, пробелы и дефисы')]
    )

    slug = models.SlugField(unique=True, blank=True, null=True, verbose_name='Слаг')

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
            MaxValueValidator(500000, message='Вес не может превышать 500 кг')
        ]
    )
    price_per_kg = models.FloatField(
        verbose_name='Цена за кг',
        validators=[
            MinValueValidator(0, message='Цена должна быть больше 0'),
            MaxValueValidator(10000, message='Цена не может превышать 10000 руб/кг')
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

    kind = models.ForeignKey(Kind, on_delete=models.PROTECT, verbose_name='Вид')

    objects = models.Manager()          # стандартный менеджер
    heavy = HeavyManager()              # менеджер для тяжёлых товаров (>5 кг)
    by_kind_manager = ByKindManager()   # менеджер с методом by_kind

    class Meta:
        verbose_name = 'Рыбный товар'
        verbose_name_plural = 'Рыбные товары'
        constraints = [
            models.CheckConstraint(
                check=models.Q(weight_grams__gt=0) & models.Q(price_per_kg__gt=0),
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
            raise ValidationError(f'Общая стоимость не может превышать {MAX_TOTAL_PRICE} руб.')

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
