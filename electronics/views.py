from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from .models import Product, Category, Brand
from .forms import ProductForm

# Главная страница
def index(request):
    categories = Category.objects.all()
    new_products = Product.objects.filter(available=True)[:8]
    context = {
        'categories': categories,
        'new_products': new_products,
    }
    return render(request, 'electronics/index.html', context)

# Список товаров
class ProductListView(ListView):
    model = Product
    template_name = 'electronics/product_list.html'
    context_object_name = 'products'
    paginate_by = 12

    def get_queryset(self):
        queryset = Product.objects.filter(available=True)
        category_slug = self.kwargs.get('category_slug')
        if category_slug:
            category = get_object_or_404(Category, slug=category_slug)
            queryset = queryset.filter(category=category)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['brands'] = Brand.objects.all()
        return context

# Детальная страница товара
class ProductDetailView(DetailView):
    model = Product
    template_name = 'electronics/product_detail.html'
    context_object_name = 'product'

# Создание товара
class ProductCreateView(CreateView):
    model = Product
    form_class = ProductForm
    template_name = 'electronics/product_form.html'
    success_url = reverse_lazy('electronics:product_list')

# Редактирование товара
class ProductUpdateView(UpdateView):
    model = Product
    form_class = ProductForm
    template_name = 'electronics/product_form.html'
    success_url = reverse_lazy('electronics:product_list')

# Удаление товара
class ProductDeleteView(DeleteView):
    model = Product
    template_name = 'electronics/product_confirm_delete.html'
    success_url = reverse_lazy('electronics:product_list')
def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('electronics:index')
    else:
        form = RegisterForm()
    return render(request, 'electronics/register.html', {'form': form})

from .forms import RegisterForm

def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('electronics:index')
    else:
        form = RegisterForm()
    return render(request, 'electronics/register.html', {'form': form})

from django.contrib.auth.decorators import login_required
from .models import Cart, CartItem

@login_required
def cart_detail(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    return render(request, 'electronics/cart.html', {'cart': cart})

@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart, _ = Cart.objects.get_or_create(user=request.user)
    item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        item.quantity += 1
        item.save()
    return redirect('electronics:cart_detail')

@login_required
def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    item.delete()
    return redirect('electronics:cart_detail')

@login_required
def update_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        if quantity > 0:
            item.quantity = quantity
            item.save()
        else:
            item.delete()
    return redirect('electronics:cart_detail')
