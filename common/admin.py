from django.contrib import admin
from .models import Product, BannerSlide, ProductSize, Like,CartItem


class ProductSizeInline(admin.TabularInline):
    model = ProductSize
    extra = 1
    fields = ['size', 'stock', 'is_available']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'brand', 'price', 'discounted_price', 'discount_percent', 'stock', 'sizes', 'get_likes_count']
    list_filter = ['category', 'brand', 'created_at']
    search_fields = ['name', 'brand', 'description']
    inlines = [ProductSizeInline]
    
    fieldsets = (
        ('Asosiy ma\'lumotlar', {
            'fields': ('name', 'category', 'brand', 'image')
        }),
        ('Narx', {
            'fields': ('price', 'discounted_price', 'discount_percent')
        }),
        ('Ta\'rif', {
            'fields': ('description', 'detailed_description', 'specifications')
        }),
        ('Razmerlar va Ombor', {
            'fields': ('sizes', 'stock'),
            'description': 'Razmerlarni bo\'sh joy bilan ajrating, masalan: S M L XL XXL XXXL'
        }),
    )
    
    def get_likes_count(self, obj):
        """Mahsulotga qo'yilgan likelar soni"""
        return obj.likes.count()
    get_likes_count.short_description = 'Likelar soni'


@admin.register(BannerSlide)
class BannerSlideAdmin(admin.ModelAdmin):
    list_display = ['title', 'order', 'is_active', 'created_at']
    list_editable = ['order', 'is_active']
    search_fields = ['title', 'subtitle']
    list_filter = ['is_active']


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ['product', 'user_ip', 'created_at']
    list_filter = ['created_at']
    search_fields = ['product__name', 'user_ip']
    readonly_fields = ['created_at']
    
    def has_add_permission(self, request):
        # Admin panel orqali qo'shishni cheklash (faqat frontend orqali qo'shiladi)
        return False
    
    def has_change_permission(self, request, obj=None):
        # O'zgartirishni cheklash
        return False



# Admin.py ning oxiriga qo'shing:

@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ['user_ip', 'product', 'size', 'quantity', 'get_subtotal', 'created_at']
    list_filter = ['created_at', 'product__category']
    search_fields = ['user_ip', 'product__name']
    readonly_fields = ['created_at', 'updated_at', 'get_subtotal']
    
    fieldsets = (
        ('Foydalanuvchi', {
            'fields': ('user_ip',)
        }),
        ('Mahsulot', {
            'fields': ('product', 'size', 'quantity')
        }),
        ('Vaqt', {
            'fields': ('created_at', 'updated_at', 'get_subtotal')
        }),
    )
    
    def get_subtotal(self, obj):
        """Jami summa"""
        return f"{int(obj.subtotal):,} so'm"
    get_subtotal.short_description = 'Jami summa'
