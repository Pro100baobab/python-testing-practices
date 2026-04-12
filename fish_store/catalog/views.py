from django.views.generic import ListView, DetailView
from .models import FishProduct, Kind, Order

from django.contrib.auth.mixins import (
    LoginRequiredMixin, PermissionRequiredMixin)
from django.views.generic import CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy

from django.contrib.auth.mixins import UserPassesTestMixin
from django.views.generic import TemplateView, View
from django.shortcuts import get_object_or_404, redirect
from .models import Cart, CartItem


class ProductListView(ListView):
    model = FishProduct
    template_name = 'catalog/product_list.html'
    context_object_name = 'products'

    def get_queryset(self):
        queryset = super().get_queryset()

        # Фильтрация по виду (type)
        type_id = self.request.GET.get('type')
        if type_id and type_id.isdigit():
            queryset = queryset.filter(kind_id=int(type_id))

        # Сортировка
        sort = self.request.GET.get('sort')
        direction = self.request.GET.get('direction', 'asc')
        allowed_sort_fields = [
            'name', 'weight_grams', 'price_per_kg',
            'quality_rating', 'kind__name']
        if sort in allowed_sort_fields:
            if direction == 'desc':
                sort = f'-{sort}'
            queryset = queryset.order_by(sort)
        else:
            queryset = queryset.order_by('name')  # по умолчанию

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['kinds'] = Kind.objects.all()
        context['current_type'] = self.request.GET.get(
            'type', '')
        context['current_sort'] = self.request.GET.get(
            'sort', 'name')
        context['current_direction'] = self.request.GET.get(
            'direction', 'asc')
        return context


class ProductDetailView(DetailView):
    model = FishProduct
    template_name = 'catalog/product_detail.html'
    context_object_name = 'product'


class AboutView(TemplateView):
    template_name = 'catalog/about.html'


class ProductCreateView(LoginRequiredMixin,
                        PermissionRequiredMixin, CreateView):
    model = FishProduct
    fields = '__all__'
    template_name = 'catalog/product_form.html'
    permission_required = 'catalog.add_fishproduct'
    success_url = reverse_lazy('catalog:product_list')


class ProductUpdateView(LoginRequiredMixin,
                        PermissionRequiredMixin, UpdateView):
    model = FishProduct
    fields = '__all__'
    template_name = 'catalog/product_form.html'
    permission_required = 'catalog.change_fishproduct'
    success_url = reverse_lazy('catalog:product_list')


class ProductDeleteView(LoginRequiredMixin,
                        PermissionRequiredMixin, DeleteView):
    model = FishProduct
    template_name = 'catalog/product_confirm_delete.html'
    permission_required = 'catalog.delete_fishproduct'
    success_url = reverse_lazy('catalog:product_list')


# --------------------------------------------------------------------
class CartView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = 'catalog/cart.html'

    def test_func(self):
        return (self.request.user.groups.filter(
            name='sales_manager').exists()
                or self.request.user.is_superuser)

    def get_context_data(self, **kwargs):
        cart, _ = Cart.objects.get_or_create(user=self.request.user,
                                             status='active')
        context = super().get_context_data(**kwargs)
        context['cart'] = cart
        return context


class AddToCartView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        return self.request.user.groups.filter(
            name='sales_manager').exists() or self.request.user.is_superuser

    def post(self, request, pk):
        product = get_object_or_404(FishProduct, pk=pk)
        try:
            quantity = float(request.POST.get('quantity', 1))
        except ValueError:
            quantity = 1

        # Ограничение: от 0.5 до 1000 кг
        MAX_QUANTITY = 1000
        MIN_QUANTITY = 0.5
        if quantity < MIN_QUANTITY:
            quantity = MIN_QUANTITY
        if quantity > MAX_QUANTITY:
            quantity = MAX_QUANTITY

        cart, _ = Cart.objects.get_or_create(user=request.user,
                                             status='active')
        item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity_kg': quantity}
        )
        if not created:
            item.quantity_kg += quantity
            # После добавления также проверим,
            # не превысило ли общее количество лимит
            if item.quantity_kg > MAX_QUANTITY:
                item.quantity_kg = MAX_QUANTITY
            item.save()
        return redirect('catalog:cart')


class CheckoutView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        return self.request.user.groups.filter(
            name='sales_manager').exists() or self.request.user.is_superuser

    def post(self, request):
        cart = get_object_or_404(Cart, user=request.user, status='active')
        # Создаём партию (заказ)
        order = Order.objects.create(cart=cart, created_by=request.user)
        cart.status = 'ordered'
        cart.save()
        return redirect('catalog:order_detail', pk=order.pk)


class OrderDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = Order
    template_name = 'catalog/order_detail.html'

    def test_func(self):
        order = self.get_object()
        return order.can_be_edited_by(self.request.user)


class RemoveFromCartView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        return self.request.user.groups.filter(
            name='sales_manager').exists() or self.request.user.is_superuser

    def post(self, request, item_pk):
        item = get_object_or_404(CartItem, pk=item_pk)
        if item.cart.user == request.user or request.user.is_superuser:
            item.delete()
        return redirect('catalog:cart')
