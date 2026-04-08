from django.db import migrations, models
import django.core.validators


def create_initial_kinds(apps, schema_editor):
    Kind = apps.get_model('catalog', 'Kind')
    kinds = ['salmon', 'cod', 'carp', 'perch', 'other']
    for kind in kinds:
        Kind.objects.create(name=kind.capitalize(), slug=kind)


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='Kind',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=20, unique=True, validators=[django.core.validators.RegexValidator(message='Только буквы, пробелы и дефисы', regex='^[a-zA-Zа-яА-Я\\s\\-]+$')], verbose_name='Название вида')),
                ('slug', models.SlugField(blank=True, null=True, unique=True, verbose_name='Слаг')),
            ],
            options={
                'verbose_name': 'Вид рыбы',
                'verbose_name_plural': 'Виды рыбы',
            },
        ),
        migrations.RunPython(create_initial_kinds),
    ]