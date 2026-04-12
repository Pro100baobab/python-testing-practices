from django.contrib import admin
from .models import Kind, FishProduct, Cart, CartItem, Order


@admin.register(Kind)
class KindAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(FishProduct)
class FishProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'kind', 'is_fresh', 'weight_grams', 'price_per_kg',
                    'small_wholesale_min_kg', 'small_wholesale_price_per_kg',
                    'large_wholesale_min_kg', 'large_wholesale_price_per_kg',
                    'country', 'quality_rating')
    list_filter = ('kind', 'is_fresh', 'country')
    search_fields = ('name', 'country')
    fieldsets = (
        (None, {
            'fields': ('name', 'kind', 'is_fresh', 'weight_grams',
                       'price_per_kg')
        }),
        ('Оптовые цены', {
            'fields': ('small_wholesale_min_kg',
                       'small_wholesale_price_per_kg',
                       'large_wholesale_min_kg',
                       'large_wholesale_price_per_kg'),
            'classes': ('collapse',)
        }),
        ('Дополнительная информация', {
            'fields': ('country', 'quality_rating'),
            'classes': ('collapse',)
        }),
    )


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    readonly_fields = \
        ('quantity_kg', 'product', 'price_per_kg', 'subtotal')
    can_delete = False


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = \
        ('id', 'user', 'status', 'created_at', 'total_price_display')
    list_filter = ('status', 'created_at')
    inlines = [CartItemInline]
    readonly_fields = ('total_price_display',)

    def total_price_display(self, obj):
        return f"{obj.total_price():.2f} руб."

    total_price_display.short_description = 'Общая стоимость'


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'cart', 'created_by', 'created_at', 'shipped')
    list_filter = ('shipped', 'created_at')
    readonly_fields = ('cart', 'created_by')
