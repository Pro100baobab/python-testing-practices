from django.urls import path
from . import views

app_name = 'catalog'

urlpatterns = [
    path('', views.ProductListView.as_view(), name='product_list'),
    path('product/<int:pk>/',
         views.ProductDetailView.as_view(), name='product_detail'),
    path('about/', views.AboutView.as_view(), name='about'),
    # CRUD для товаров
    path('product/add/',
         views.ProductCreateView.as_view(), name='product_create'),
    path('product/<int:pk>/edit/',
         views.ProductUpdateView.as_view(), name='product_edit'),
    path('product/<int:pk>/delete/',
         views.ProductDeleteView.as_view(), name='product_delete'),
    # Корзина и партии
    path('cart/', views.CartView.as_view(), name='cart'),
    path('cart/add/<int:pk>/',
         views.AddToCartView.as_view(), name='cart_add'),
    path('cart/checkout/',
         views.CheckoutView.as_view(), name='checkout'),
    path('order/<int:pk>/',
         views.OrderDetailView.as_view(), name='order_detail'),
    path('cart/remove/<int:item_pk>/',
         views.RemoveFromCartView.as_view(), name='cart_remove'),
]
