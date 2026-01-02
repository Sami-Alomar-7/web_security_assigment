from django.db import models

class Product(models.Model):
    """Sensitive product data for SQL injection"""
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    is_sensitive = models.BooleanField(default=False)
    
    def __str__(self):
        return self.name
