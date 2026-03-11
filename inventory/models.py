from django.db import models

class Product(models.Model):

    name = models.CharField(max_length=200)
    category = models.CharField(max_length=100)
    quantity = models.IntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    
    image = models.ImageField(upload_to='product_images/', null=True, blank=True)

    added_date = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name