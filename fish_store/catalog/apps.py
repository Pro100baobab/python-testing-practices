from django.apps import AppConfig
from django.db.models.signals import post_migrate
import sys


def create_groups_and_permissions(sender, **kwargs):
    from django.contrib.auth.models import Group, Permission
    from django.contrib.contenttypes.models import ContentType
    from catalog.models import FishProduct, Cart, Order

    # Группа товароведа
    merch_group, _ = Group.objects.get_or_create(name='merchandiser')
    product_ct = ContentType.objects.get_for_model(FishProduct)
    merch_perms = Permission.objects.filter(
        content_type=product_ct,
        codename__in=['add_fishproduct', 'change_fishproduct',
                      'delete_fishproduct']
    )
    merch_group.permissions.set(merch_perms)

    # Группа менеджера по продажам
    sales_group, _ = Group.objects.get_or_create(name='sales_manager')
    cart_ct = ContentType.objects.get_for_model(Cart)
    order_ct = ContentType.objects.get_for_model(Order)
    sales_perms = Permission.objects.filter(
        content_type__in=[cart_ct, order_ct])
    sales_group.permissions.set(sales_perms)


class CatalogConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'catalog'

    def ready(self):
        if ('collectstatic' in sys.argv or 'migrate' in sys.argv
                or 'makemigrations' in sys.argv):
            return
        post_migrate.connect(
            create_groups_and_permissions, sender=self)
