from django.db import models
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.models import User  # Agar yo'q bo'lsa

class Product(models.Model):
    CATEGORY_CHOICES = [
        ('erkaklar','Erkaklar'),
        ('ayollar','Ayollar'),
        ('bolalar','Bolalar'),
        ('aksessuarlar','Aksessuarlar'),
    ]
    category = models.CharField(max_length=50,choices=CATEGORY_CHOICES,default='erkaklar',verbose_name="Kategoriya")
    name = models.CharField(max_length=255,verbose_name="Nomi")
    description = models.TextField(blank=True, null=True, verbose_name="Qisqacha ma'lumot")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Narxi")
    discounted_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Chegirmali narx")
    discount_percent = models.PositiveIntegerField(default=0, verbose_name="Chegirma foizi")
    image = models.ImageField(upload_to='products/', verbose_name="Rasm")
    
    # Qo'shimcha maydonlar
    detailed_description = models.TextField(blank=True, null=True, verbose_name="Batafsil ma'lumot")
    specifications = models.TextField(blank=True, null=True, verbose_name="Texnik xususiyatlar")
    brand = models.CharField(max_length=100, blank=True, null=True, verbose_name="Brend")
    stock = models.PositiveIntegerField(default=0, verbose_name="Omborda")
    
    # RAZMERLAR - bir joyga bo'sh joy bilan yoziladi: "S M L XL XXL XXXL"
    sizes = models.CharField(
        max_length=255, 
        blank=True, 
        null=True, 
        verbose_name="Razmerlar",
        help_text="Bo'sh joy bilan ajrating, masalan: S M L XL XXL XXXL"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = "product"
        verbose_name = _('Mahsulot')
        verbose_name_plural = _("Mahsulotlar")
    
    def __str__(self):
        return f"{self.name}"
    
    def get_sizes_list(self):
        """Razmerlarni ro'yxat ko'rinishida qaytaradi"""
        if self.sizes:
            return [size.strip().upper() for size in self.sizes.split() if size.strip()]
        return []


class ProductSize(models.Model):
    """Mahsulot razmerlari"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='product_size')
    size = models.CharField(max_length=20, verbose_name="Razmer")  # Masalan: S, M, L, XL, 42, 43, 44
    stock = models.PositiveIntegerField(default=0, verbose_name="Omborda")
    is_available = models.BooleanField(default=True, verbose_name="Mavjud")
    
    class Meta:
        db_table = "product_size"
        verbose_name = "Mahsulot razmeri"
        verbose_name_plural = "Mahsulot razmerlari"
        unique_together = ['product', 'size']  # Bir mahsulotda bir razmer faqat bir marta
    
    def __str__(self):
        return f"{self.product.name} - {self.size}"


# YANGI MODEL - Sevimlilar uchun
class Like(models.Model):
    """Yoqtirilgan mahsulotlar"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='likes')
    user_ip = models.GenericIPAddressField(verbose_name="Foydalanuvchi IP")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = "product_like"
        verbose_name = "Yoqtirilgan"
        verbose_name_plural = "Yoqtirilganlar"
        unique_together = ['product', 'user_ip']  # Bir IP dan bir mahsulotga faqat bir like
    
    def __str__(self):
        return f"{self.product.name} - {self.user_ip}"


# YANGI MODEL - Slider uchun
class BannerSlide(models.Model):
    title = models.CharField(max_length=200, verbose_name="Sarlavha")
    subtitle = models.CharField(max_length=300, verbose_name="Qo'shimcha matn", blank=True)
    image = models.ImageField(upload_to='banners/', verbose_name="Rasm")
    button_text = models.CharField(max_length=100, default="Xaridlarga o'tish", verbose_name="Tugma matni")
    button_link = models.CharField(max_length=500, default="#", verbose_name="Tugma havolasi")
    background_color = models.CharField(
        max_length=50, 
        default="linear-gradient(135deg, #6B0F9C 0%, #9B4DCA 100%)",
        verbose_name="Fon rangi",
        help_text="CSS gradient yoki oddiy rang"
    )
    order = models.IntegerField(default=0, verbose_name="Tartib")
    is_active = models.BooleanField(default=True, verbose_name="Faol")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = "banner_slide"
        verbose_name = _('Banner Slayd')
        verbose_name_plural = _("Banner Slaydlar")
        ordering = ['order']
    
    def __str__(self):
        return self.title
# MODELS.PY GA QO'SHILADIGAN KOD
# ============================================

# Import qismiga qo'shing:

# Models.py ning oxiriga qo'shing:

class CartItem(models.Model):
    """Savat mahsulotlari modeli"""
    user_ip = models.GenericIPAddressField(verbose_name="Foydalanuvchi IP")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='cart_items')
    quantity = models.PositiveIntegerField(default=1, verbose_name="Miqdori")
    size = models.CharField(max_length=10, blank=True, null=True, verbose_name="Razmer")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = "cart_item"
        ordering = ['-created_at']
        verbose_name = 'Savat mahsuloti'
        verbose_name_plural = 'Savat mahsulotlari'
    
    def __str__(self):
        return f"{self.user_ip} - {self.product.name}"
    
    @property
    def subtotal(self):
        """Mahsulot uchun jami summa"""
        if self.product.discount_percent > 0:
            return self.product.discounted_price * self.quantity
        return self.product.price * self.quantity


# Migration yaratish:
# python manage.py makemigrations
# python manage.py migrate
