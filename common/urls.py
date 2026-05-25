from django.urls import path
from . import views

app_name = 'common'

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('yoqtirilganlar/likes/', views.LikesView.as_view(), name='likes'),
    path('toggle-like/<int:product_id>/', views.toggle_like, name='toggle_like'),
    path('products/', views.product_list, name='product_list'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),
    path('haridlar/cart/', views.cart_view, name='cart'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('update-cart/<int:item_id>/', views.update_cart_item, name='update_cart_item'),
    path('remove-from-cart/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart-count/', views.get_cart_count, name='cart_count'),
    path('clear-cart/', views.clear_cart, name='clear_cart'),
]
