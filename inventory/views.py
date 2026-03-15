from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.core.paginator import Paginator
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User, Group
from django.db.models import Sum
from rest_framework.decorators import api_view
from rest_framework.response import Response
import csv
import json

from .models import Product
from .serializers import ProductSerializer


# =========================
# Role Helper Functions
# =========================

def is_admin(user):
    return user.groups.filter(name='Admin').exists()

def is_staff_member(user):
    return user.groups.filter(name='Staff').exists()

def is_employee(user):
    return user.groups.filter(name='Employee').exists()


# =========================
# Auth Views
# =========================

def user_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, "Login successful!")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, 'login.html')


@login_required(login_url='login')
def user_logout(request):
    logout(request)
    messages.success(request, "Logged out successfully.")
    return redirect('login')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")
        role = request.POST.get("role")

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect("register")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect("register")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return redirect("register")

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        if role in ["Admin", "Staff", "Employee"]:
            group, created = Group.objects.get_or_create(name=role)
            user.groups.add(group)

        messages.success(request, "Registration successful. Please login.")
        return redirect("login")

    return render(request, "register.html")


# =========================
# Dashboard
# =========================

@login_required(login_url='login')
def dashboard(request):
    all_products = Product.objects.all().order_by('-id')
    products = all_products[:5]

    total_products = all_products.count()
    total_categories = all_products.values('category').distinct().count()
    total_stock = all_products.aggregate(Sum('quantity'))['quantity__sum'] or 0
    inventory_value = sum((p.price or 0) * (p.quantity or 0) for p in all_products)

    chart_products = all_products[:8]
    chart_labels = [p.name for p in chart_products]
    chart_data = [p.quantity for p in chart_products]

    category_counts = {}
    for product in all_products:
        category_name = product.category if product.category else "Uncategorized"
        category_counts[category_name] = category_counts.get(category_name, 0) + 1

    category_labels = list(category_counts.keys())
    category_data = list(category_counts.values())

    low_stock_products = all_products.filter(quantity__lt=5)[:5]

    context = {
        "products": products,
        "total_products": total_products,
        "total_categories": total_categories,
        "total_stock": total_stock,
        "inventory_value": inventory_value,
        "chart_labels": json.dumps(chart_labels),
        "chart_data": json.dumps(chart_data),
        "category_labels": json.dumps(category_labels),
        "category_data": json.dumps(category_data),
        "low_stock_products": low_stock_products,
    }

    return render(request, "dashboard.html", context)


# =========================
# Product Views
# =========================

@login_required(login_url='login')
def product_list(request):
    query = request.GET.get('q')
    category = request.GET.get('category')

    products = Product.objects.all().order_by('-id')

    if query:
        products = products.filter(name__icontains=query)

    if category:
        products = products.filter(category=category)

    paginator = Paginator(products, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categories = Product.objects.values_list('category', flat=True).distinct()

    context = {
        'page_obj': page_obj,
        'categories': categories
    }

    return render(request, 'product_list.html', context)


@login_required(login_url='login')
def add_product(request):
    if not (is_admin(request.user) or is_staff_member(request.user)):
        messages.error(request, "You do not have permission to add products.")
        return redirect('dashboard')

    if request.method == "POST":
        name = request.POST.get("name")
        category = request.POST.get("category")
        quantity = request.POST.get("quantity")
        price = request.POST.get("price")
        image = request.FILES.get("image")

        Product.objects.create(
            name=name,
            category=category,
            quantity=quantity,
            price=price,
            image=image
        )

        messages.success(request, "Product added successfully.")
        return redirect("product_list")

    return render(request, "add_product.html")


@login_required(login_url='login')
def update_product(request, id):
    if not (is_admin(request.user) or is_staff_member(request.user)):
        messages.error(request, "You do not have permission to update products.")
        return redirect('product_list')

    product = get_object_or_404(Product, id=id)

    if request.method == "POST":
        product.name = request.POST.get("name")
        product.category = request.POST.get("category")
        product.quantity = request.POST.get("quantity")
        product.price = request.POST.get("price")

        if request.FILES.get("image"):
            product.image = request.FILES.get("image")

        product.save()
        messages.success(request, "Product updated successfully.")
        return redirect("product_list")

    return render(request, "update_product.html", {"product": product})


@login_required(login_url='login')
def delete_product(request, id):
    if not is_admin(request.user):
        messages.error(request, "Only Admin can delete products.")
        return redirect('product_list')

    product = get_object_or_404(Product, id=id)
    product.delete()
    messages.success(request, "Product deleted successfully.")
    return redirect("product_list")


@login_required(login_url='login')
def export_csv(request):
    if not (is_admin(request.user) or is_staff_member(request.user)):
        messages.error(request, "You do not have permission to export data.")
        return redirect('dashboard')

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="products.csv"'

    writer = csv.writer(response)
    writer.writerow(['Name', 'Category', 'Quantity', 'Price'])

    products = Product.objects.all()

    for product in products:
        writer.writerow([product.name, product.category, product.quantity, product.price])

    return response


# =========================
# API Views
# =========================

@api_view(['GET'])
def api_products(request):
    products = Product.objects.all()
    serializer = ProductSerializer(products, many=True)
    return Response(serializer.data)


@api_view(['POST'])
def api_add_product(request):
    serializer = ProductSerializer(data=request.data)

    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=201)

    return Response(serializer.errors, status=400)


@api_view(['PUT'])
def api_update_product(request, id):
    product = get_object_or_404(Product, id=id)
    serializer = ProductSerializer(product, data=request.data)

    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)

    return Response(serializer.errors, status=400)


@api_view(['DELETE'])
def api_delete_product(request, id):
    product = get_object_or_404(Product, id=id)
    product.delete()
    return Response({"message": "Deleted successfully"}, status=200)

def forgot_password_view(request):
    if request.method == "POST":
        email = request.POST.get("email")
        messages.success(request, f"Password reset link request received for {email}.")
        return redirect("login")

    return render(request, "forgot_password.html")