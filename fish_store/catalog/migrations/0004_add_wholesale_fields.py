from django.db import migrations, models
import django.core.validators


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0003_after_fishproduct_kind'),
    ]

    operations = [
        migrations.AddField(
            model_name='fishproduct',
            name='small_wholesale_min_kg',
            field=models.FloatField(default=0, validators=[django.core.validators.MinValueValidator(0)], verbose_name='Мин. кг для мелкого опта'),
        ),
        migrations.AddField(
            model_name='fishproduct',
            name='small_wholesale_price_per_kg',
            field=models.FloatField(blank=True, null=True, validators=[django.core.validators.MinValueValidator(0)], verbose_name='Цена за кг (мелкий опт)'),
        ),
        migrations.AddField(
            model_name='fishproduct',
            name='large_wholesale_min_kg',
            field=models.FloatField(default=0, validators=[django.core.validators.MinValueValidator(0)], verbose_name='Мин. кг для крупного опта'),
        ),
        migrations.AddField(
            model_name='fishproduct',
            name='large_wholesale_price_per_kg',
            field=models.FloatField(blank=True, null=True, validators=[django.core.validators.MinValueValidator(0)], verbose_name='Цена за кг (крупный опт)'),
        ),
    ]