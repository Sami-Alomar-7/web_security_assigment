#!/bin/bash

echo "🔧 Setting up Vulnerable Django App..."
echo "📦 Applying database migrations..."

python manage.py makemigrations sqli_vuln
python manage.py migrate sqli_vuln

python manage.py makemigrations core
python manage.py migrate core

python manage.py makemigrations
python manage.py migrate

echo "👤 Creating admin user..."
python manage.py shell << EOF
from django.contrib.auth.models import User
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print("✅ Superuser created: admin/admin123")
else:
    print("⚠️ Superuser already exists")
EOF

echo "👥 Creating test users..."
python manage.py shell << EOF
from django.contrib.auth.models import User
from core.models import UserProfile, Friend
from sqli_vuln.models import Product

# Create test users
users = [
    ('alice', 'alice123', 'alice@example.com'),
    ('bob', 'bob123', 'bob@example.com'),
    ('victim', 'victim123', 'victim@example.com'),
    ('attacker', 'attacker123', 'attacker@example.com'),
]

for username, password, email in users:
    if not User.objects.filter(username=username).exists():
        user = User.objects.create_user(username=username, password=password, email=email)
        # Store raw password in UserProfile
        UserProfile.objects.create(
            user=user, 
            nickname=f'{username}_original',
            raw_password=password  # Store plain text password
        )
        print(f"✅ Created: {username}/{password}")
    else:
        # Update existing user's raw password
        user = User.objects.get(username=username)
        profile, created = UserProfile.objects.get_or_create(user=user)
        profile.raw_password = password
        profile.bio="Hi there, we are working with django not ubuntu seed...! :)"
        profile.save()
        print(f"✅ Updated raw password for: {username}")

# Create sensitive products for SQL injection
products = [
    ('Public Product', 99.99, 'Normal product visible to all', False),
    ('Secret Document', 0.0, 'Confidential: Admin password is admin123', True),
    ('User Database', 0.0, 'Contains all user credentials and personal data', True),
    ('Credit Cards', 0.0, 'Card numbers: 4111-1111-1111-1111', True),
]

for name, price, description, is_sensitive in products:
    if not Product.objects.filter(name=name).exists():
        Product.objects.create(
            name=name,
            price=price,
            description=description,
            is_sensitive=is_sensitive
        )
        print(f"✅ Created product: {name}")
    else:
        print(f"Product: {name} already exists")

print("🎉 Test data created successfully!")
EOF

echo "📁 Collecting static files..."
python manage.py collectstatic --noinput

echo "🚀 Starting Django server..."
exec python manage.py runserver 0.0.0.0:8000