from django.views.generic import ListView, DetailView, TemplateView
from .models import FishProduct, Kind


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
        allowed_sort_fields = ['name', 'weight_grams', 'price_per_kg', 'quality_rating', 'kind__name']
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
        context['current_type'] = self.request.GET.get('type', '')
        context['current_sort'] = self.request.GET.get('sort', 'name')
        context['current_direction'] = self.request.GET.get('direction', 'asc')
        return context


class ProductDetailView(DetailView):
    model = FishProduct
    template_name = 'catalog/product_detail.html'
    context_object_name = 'product'


class AboutView(TemplateView):
    template_name = 'catalog/about.html'
