from django.db import models
from django.urls import reverse

class Category(models.Model):
    """Категория товаров"""
    name = models.CharField("Название", max_length=100)
    slug = models.SlugField(unique=True)
    image = models.ImageField("Изображение", upload_to='categories/', blank=True, null=True)

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('electronics:product_list_by_category', args=[self.slug])

class Brand(models.Model):
    """Бренд"""
    name = models.CharField("Название", max_length=100)
    slug = models.SlugField(unique=True)
    logo = models.ImageField("Логотип", upload_to='brands/', blank=True, null=True)

    class Meta:
        verbose_name = "Бренд"
        verbose_name_plural = "Бренды"

    def __str__(self):
        return self.name

class Product(models.Model):
    """Товар"""
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products', verbose_name="Категория")
    brand = models.ForeignKey(Brand, on_delete=models.SET_NULL, null=True, blank=True, related_name='products', verbose_name="Бренд")
    name = models.CharField("Название", max_length=200)
    slug = models.SlugField(unique=True)
    image = models.ImageField("Изображение", upload_to='products/', blank=True, null=True)
    description = models.TextField("Описание", blank=True)
    price = models.DecimalField("Цена", max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField("На складе", default=0)
    available = models.BooleanField("Доступен", default=True)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"
        ordering = ['-created']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('electronics:product_detail', args=[self.slug])
class Cart(models.Model):
    user = models.OneToOneField('auth.User', on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField(auto_now_add=True)

    def total_price(self):
        return sum(item.total_price() for item in self.items.all())

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def total_price(self):
        return self.product.price * self.quantity
