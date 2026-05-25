from django.shortcuts import render
from common import models
from django.views import View
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from .models import Product, Like
import json
from django.views.decorators.http import require_POST
from .models import CartItem  # Agar import qismida yo'q bo'lsa



def get_client_ip(request):
    """Foydalanuvchi IP manzilini olish"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


class HomeView(View):
    def get(self, request):
        user_ip = get_client_ip(request)
        products = models.Product.objects.all()
        
        # Har bir mahsulot uchun like bosilganligini tekshirish
        liked_product_ids = Like.objects.filter(user_ip=user_ip).values_list('product_id', flat=True)
        
        context = {
            "products": products,
            "slides": models.BannerSlide.objects.filter(is_active=True).order_by('order'),
            "liked_product_ids": list(liked_product_ids),
        }
        return render(request, "index.html", context)


class LikesView(View):
    def get(self, request):
        user_ip = get_client_ip(request)
        # Foydalanuvchi yoqtirgan mahsulotlarni olish
        liked_products = Product.objects.filter(likes__user_ip=user_ip).order_by('-likes__created_at')
        
        context = {
            "liked_products": liked_products,
        }
        return render(request, "Yoqtirilganlar/likes.html", context)


def toggle_like(request, product_id):
    """Mahsulotni yoqtirish/rad etish"""
    if request.method == 'POST':
        try:
            user_ip = get_client_ip(request)
            print(f"DEBUG: Product ID: {product_id}, User IP: {user_ip}")  # Debug uchun
            
            product = get_object_or_404(Product, id=product_id)
            print(f"DEBUG: Product found: {product.name}")  # Debug uchun
            
            # Like mavjudligini tekshirish
            like, created = Like.objects.get_or_create(
                product=product,
                user_ip=user_ip
            )
            
            if not created:
                # Agar like mavjud bo'lsa, uni o'chirish
                like.delete()
                print(f"DEBUG: Like deleted for product {product_id}")  # Debug uchun
                return JsonResponse({
                    'status': 'unliked',
                    'message': 'Sevimlilardan olib tashlandi'
                })
            else:
                # Yangi like qo'shildi
                print(f"DEBUG: New like created for product {product_id}")  # Debug uchun
                return JsonResponse({
                    'status': 'liked',
                    'message': 'Sevimlilarga qo\'shildi'
                })
        except Product.DoesNotExist:
            print(f"ERROR: Product {product_id} not found")  # Debug uchun
            return JsonResponse({
                'status': 'error',
                'message': 'Mahsulot topilmadi'
            }, status=404)
        except Exception as e:
            print(f"ERROR: {str(e)}")  # Debug uchun
            import traceback
            traceback.print_exc()  # To'liq xatolik stackini chiqarish
            return JsonResponse({
                'status': 'error',
                'message': f'Xatolik yuz berdi: {str(e)}'
            }, status=500)
    
    return JsonResponse({
        'status': 'error',
        'message': 'Faqat POST so\'rov qabul qilinadi'
    }, status=400)


def product_list(request):
    """Barcha yoki kategoriya bo'yicha mahsulotlarni ko'rsatish"""
    category = request.GET.get('category', '')  # URL dan ?category=erkaklar olish
    products = Product.objects.all().order_by('-created_at')
    if category:
        products = products.filter(category=category)
    
    # Foydalanuvchi yoqtirgan mahsulotlar
    user_ip = get_client_ip(request)
    liked_product_ids = Like.objects.filter(user_ip=user_ip).values_list('product_id', flat=True)
    
    # Kategoriya nomi chiroyli ko'rinishi uchun
    category_names = {
        'erkaklar': 'Erkaklar Kiyimi',
        'ayollar': 'Ayollar Kiyimi',
        'bolalar': 'Bolalar Kiyimi',
        'aksessuarlar': 'Aksessuarlar',
    }
    return render(request, 'Haridlar/product.html', {
        'products': products,
        'active_category': category,
        'category_title': category_names.get(category, 'Barcha Mahsulotlar'),
        'liked_product_ids': list(liked_product_ids),
    })


def product_detail(request, pk):
    """Bitta mahsulotning batafsil ma'lumotlarini JSON formatida qaytarish"""
    product = get_object_or_404(Product, pk=pk)
    sizes_list = product.get_sizes_list()
    data = {
        'id': product.id,
        'name': product.name,
        'description': product.description,
        'detailed_description': product.detailed_description,
        'specifications': product.specifications,
        'brand': product.brand,
        'price': str(product.price),
        'discounted_price': str(product.discounted_price),
        'discount_percent': product.discount_percent,
        'stock': product.stock,
        'image': product.image.url if product.image else '',
        'sizes': sizes_list,
        'category': product.category,
    }
    return JsonResponse(data)
# ============================================
# VIEWS.PY GA QO'SHILADIGAN KOD
# ============================================

# Import qismiga qo'shing:
# ============================================
# SAVAT (CART) VIEWS - views.py oxiriga qo'shing
# ============================================

@require_POST
def add_to_cart(request, product_id):
    """Mahsulotni savatga qo'shish"""
    try:
        data = json.loads(request.body)
        size = data.get('size', None)
        quantity = int(data.get('quantity', 1))
        
        product = Product.objects.get(id=product_id)
        user_ip = get_client_ip(request)
        
        # Savat itemni topish yoki yaratish
        cart_item, created = CartItem.objects.get_or_create(
            user_ip=user_ip,
            product=product,
            size=size,
            defaults={'quantity': quantity}
        )
        
        if not created:
            # Agar mahsulot allaqachon savatda bo'lsa, miqdorni qo'shish
            cart_item.quantity += quantity
            cart_item.save()
        
        # Savat itemlar sonini qaytarish
        cart_count = CartItem.objects.filter(user_ip=user_ip).count()
        
        return JsonResponse({
            'status': 'success',
            'message': 'Mahsulot savatga qo\'shildi',
            'cart_count': cart_count
        })
        
    except Product.DoesNotExist:
        return JsonResponse({
            'status': 'error',
            'message': 'Mahsulot topilmadi'
        }, status=404)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        }, status=400)


def cart_view(request):
    """Savat sahifasi"""
    user_ip = get_client_ip(request)
    cart_items = CartItem.objects.filter(user_ip=user_ip).select_related('product')
    
    total = 0
    for item in cart_items:
        if item.product.discount_percent > 0:
            item.item_subtotal = item.product.discounted_price * item.quantity
        else:
            item.item_subtotal = item.product.price * item.quantity
        total += item.item_subtotal
    
    delivery_fee = 30000 if total > 0 and total < 500000 else 0
    grand_total = total + delivery_fee
    
    context = {
        'cart_items': cart_items,
        'total': total,
        'delivery_fee': delivery_fee,
        'grand_total': grand_total,
        'items_count': cart_items.count()
    }
    
    return render(request, 'Haridlar/cart.html', context)


@require_POST
def update_cart_item(request, item_id):
    """Savat mahsuloti miqdorini o'zgartirish"""
    try:
        data = json.loads(request.body)
        quantity = int(data.get('quantity', 1))
        user_ip = get_client_ip(request)
        
        cart_item = CartItem.objects.get(id=item_id, user_ip=user_ip)
        
        if quantity <= 0:
            cart_item.delete()
            cart_count = CartItem.objects.filter(user_ip=user_ip).count()
            return JsonResponse({
                'status': 'success',
                'message': 'Mahsulot savatdan o\'chirildi',
                'cart_count': cart_count
            })
        
        cart_item.quantity = quantity
        cart_item.save()
        
        # Yangi jami summani hisoblash
        if cart_item.product.discount_percent > 0:
            subtotal = cart_item.product.discounted_price * quantity
        else:
            subtotal = cart_item.product.price * quantity
        
        # Umumiy jami
        cart_items = CartItem.objects.filter(user_ip=user_ip)
        total = sum([
            item.product.discounted_price * item.quantity if item.product.discount_percent > 0 
            else item.product.price * item.quantity 
            for item in cart_items
        ])
        
        delivery_fee = 30000 if total > 0 and total < 500000 else 0
        grand_total = total + delivery_fee
        
        return JsonResponse({
            'status': 'success',
            'subtotal': float(subtotal),
            'total': float(total),
            'delivery_fee': delivery_fee,
            'grand_total': float(grand_total),
            'message': 'Miqdor yangilandi'
        })
        
    except CartItem.DoesNotExist:
        return JsonResponse({
            'status': 'error',
            'message': 'Savat mahsuloti topilmadi'
        }, status=404)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        }, status=400)


@require_POST
def remove_from_cart(request, item_id):
    """Mahsulotni savatdan o'chirish"""
    try:
        user_ip = get_client_ip(request)
        cart_item = CartItem.objects.get(id=item_id, user_ip=user_ip)
        cart_item.delete()
        
        cart_count = CartItem.objects.filter(user_ip=user_ip).count()
        
        # Yangi jami hisoblash
        cart_items = CartItem.objects.filter(user_ip=user_ip)
        total = sum([
            item.product.discounted_price * item.quantity if item.product.discount_percent > 0 
            else item.product.price * item.quantity 
            for item in cart_items
        ])
        
        delivery_fee = 30000 if total > 0 and total < 500000 else 0
        grand_total = total + delivery_fee
        
        return JsonResponse({
            'status': 'success',
            'message': 'Mahsulot savatdan o\'chirildi',
            'cart_count': cart_count,
            'total': float(total),
            'delivery_fee': delivery_fee,
            'grand_total': float(grand_total)
        })
        
    except CartItem.DoesNotExist:
        return JsonResponse({
            'status': 'error',
            'message': 'Savat mahsuloti topilmadi'
        }, status=404)


def get_cart_count(request):
    """Savatdagi mahsulotlar sonini olish"""
    user_ip = get_client_ip(request)
    count = CartItem.objects.filter(user_ip=user_ip).count()
    return JsonResponse({'cart_count': count})


@require_POST
def clear_cart(request):
    """Savatni tozalash"""
    user_ip = get_client_ip(request)
    CartItem.objects.filter(user_ip=user_ip).delete()
    return JsonResponse({
        'status': 'success',
        'message': 'Savat tozalandi',
        'cart_count': 0
    })
