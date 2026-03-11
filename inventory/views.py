from django.shortcuts import render, redirect
from .models import Product
import csv
from django.http import HttpResponse


from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required

from django.db.models import Sum

import json


from rest_framework.decorators import api_view
from rest_framework.response import Response
from .serializers import ProductSerializer

from django.db.models import Count

from django.core.paginator import Paginator

def is_admin(user):
    return user.groups.filter(name='Admin').exists()

def is_staff(user):
    return user.groups.filter(name='Staff').exists()

def is_employee(user):
    return user.groups.filter(name='Employee').exists()

@login_required
def add_product(request):

    if not (is_admin(request.user) or is_staff(request.user)):
        return redirect('dashboard')
    
@login_required
def delete_product(request, id):

    if not is_admin(request.user):
        return redirect('product_list')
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

    return Response(serializer.data)

@api_view(['PUT'])
def api_update_product(request, id):

    product = Product.objects.get(id=id)
    serializer = ProductSerializer(product, data=request.data)

    if serializer.is_valid():
        serializer.save()

    return Response(serializer.data)

@api_view(['DELETE'])
def api_delete_product(request, id):

    product = Product.objects.get(id=id)
    product.delete()

    return Response({"message": "Deleted"})


# List products
@login_required
def product_list(request):

    query = request.GET.get('q')
    category = request.GET.get('category')

    products = Product.objects.all()

    if query:
        products = products.filter(name__icontains=query)

    if category:
        products = products.filter(category=category)

    paginator = Paginator(products, 5)   # 5 products per page

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    categories = Product.objects.values_list('category', flat=True).distinct()

    context = {
        'page_obj': page_obj,
        'categories': categories
    }

    return render(request, 'product_list.html', context)
# Add product
@login_required
def add_product(request):

    if request.method == "POST":

        name = request.POST['name']
        category = request.POST['category']
        quantity = request.POST['quantity']
        price = request.POST['price']
        image = request.FILES.get('image')

        Product.objects.create(
            name=name,
            category=category,
            quantity=quantity,
            price=price,
            image=image
        )

        return redirect('product_list')

    return render(request, 'add_product.html')


# Update product
@login_required
def update_product(request, id):

    product = Product.objects.get(id=id)

    if request.method == "POST":

        product.name = request.POST['name']
        product.category = request.POST['category']
        product.quantity = request.POST['quantity']
        product.price = request.POST['price']

        if request.FILES.get('image'):
            product.image = request.FILES.get('image')

        product.save()

        return redirect('product_list')

    return render(request, 'update_product.html', {'product': product})

# Delete product
@login_required
def delete_product(request, id):

    product = Product.objects.get(id=id)
    product.delete()

    return redirect('product_list')

@login_required
def dashboard(request):

    products = Product.objects.all()

    total_products = products.count()

    total_categories = products.values('category').distinct().count()

    total_stock = sum(p.quantity for p in products)

    inventory_value = sum(p.quantity * p.price for p in products)


    # Chart Data

    chart_labels = []
    chart_data = []

    for p in products:
        chart_labels.append(p.name)
        chart_data.append(p.quantity)


    # Category Chart

    category_labels = []
    category_data = []

    categories = products.values('category').distinct()

    for c in categories:
        category_labels.append(c['category'])
        count = products.filter(category=c['category']).count()
        category_data.append(count)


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
    }

    return render(request,'dashboard.html',context)


def export_csv(request):

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="products.csv"'

    writer = csv.writer(response)

    writer.writerow(['Name', 'Category', 'Quantity', 'Price'])

    products = Product.objects.all()

    for product in products:
        writer.writerow([product.name, product.category, product.quantity, product.price])

    return response

def user_login(request):

    if request.method == "POST":

        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('dashboard')

    return render(request, 'login.html')

def user_logout(request):

    logout(request)
    return redirect('login')

