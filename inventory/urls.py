from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('products/', views.product_list, name='product_list'),
    path('add/', views.add_product, name='add_product'),
    path('update/<int:id>', views.update_product, name='update_product'),
    path('delete/<int:id>', views.delete_product, name='delete_product'),
    path('export/', views.export_csv, name='export_csv'),

    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('register/', views.register_view, name='register'),
    
    path('forgot-password/', views.forgot_password_view, name='forgot_password'),   
    path('api/products/', views.api_products, name='api_products'),
    path('api/add-product/', views.api_add_product, name='api_add_product'),
    path('api/update-product/<int:id>/', views.api_update_product, name='api_update_product'),
    path('api/delete-product/<int:id>/', views.api_delete_product, name='api_delete_product'),
]