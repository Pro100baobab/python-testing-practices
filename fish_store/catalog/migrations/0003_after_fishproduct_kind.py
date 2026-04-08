from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0002_kind'),
    ]

    operations = [
        # Добавляем новое поле kind как ForeignKey
        migrations.AddField(
            model_name='fishproduct',
            name='kind_new',
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.PROTECT, to='catalog.kind', verbose_name='Вид'),
        ),
        # Переносим данные: сопоставляем старое строковое значение с объектом Kind
        migrations.RunSQL(
            """
            UPDATE catalog_fishproduct
            SET kind_new_id = (
                SELECT id FROM catalog_kind
                WHERE LOWER(catalog_kind.name) = LOWER(catalog_fishproduct.kind)
            );
            """,
            reverse_sql="UPDATE catalog_fishproduct SET kind_new_id = NULL;"
        ),
        # Делаем поле NOT NULL
        migrations.AlterField(
            model_name='fishproduct',
            name='kind_new',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='catalog.kind', verbose_name='Вид'),
        ),
        # Удаляем старое поле
        migrations.RemoveField(
            model_name='fishproduct',
            name='kind',
        ),
        # Переименовываем новое поле
        migrations.RenameField(
            model_name='fishproduct',
            old_name='kind_new',
            new_name='kind',
        ),
        # Добавляем CheckConstraint
        migrations.AddConstraint(
            model_name='fishproduct',
            constraint=models.CheckConstraint(check=models.Q(('weight_grams__gt', 0), ('price_per_kg__gt', 0)), name='positive_weight_and_price'),
        ),
    ]