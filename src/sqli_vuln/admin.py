from django.contrib import admin
from .models import Product

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'is_sensitive']
    list_filter = ['is_sensitive']
    search_fields = ['name', 'description']
