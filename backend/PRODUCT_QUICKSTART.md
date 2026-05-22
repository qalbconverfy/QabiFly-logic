# QabiFly Product System - Quick Start Guide

## 5-Minute Setup

### Prerequisites
- Django backend running (see DOCKER_SETUP.md)
- Authenticated user with SHOPKEEPER role

### 1. Get Authentication Token

```bash
# Send OTP
curl -X POST http://localhost:8000/api/auth/send-otp \
  -H "Content-Type: application/json" \
  -d '{"phone_number": "+919876543210"}'

# Verify OTP and get tokens
curl -X POST http://localhost:8000/api/auth/verify-otp \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "+919876543210",
    "otp": "123456"
  }'

# Extract access_token from response
```

### 2. Create a Product (As Shopkeeper)

```bash
ACCESS_TOKEN="<your_access_token>"

curl -X POST http://localhost:8000/api/products \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Fresh Apples",
    "description": "Organic red apples from Himachal Pradesh",
    "category": 1,
    "base_price": 120.00,
    "discount_price": 99.00,
    "unit": "kg",
    "stock_quantity": 500,
    "is_active": true
  }'
```

### 3. List All Products

```bash
curl http://localhost:8000/api/products
```

### 4. Search Products

```bash
# Search by name
curl "http://localhost:8000/api/products?search=apple"

# Filter by category
curl "http://localhost:8000/api/products?category=1"

# Sort by rating
curl "http://localhost:8000/api/products?ordering=-rating"
```

---

## Common Operations

### Get Categories

```python
import requests

response = requests.get('http://localhost:8000/api/categories')
categories = response.json()['results']

for cat in categories:
    print(f"{cat['name']} ({cat['product_count']} products)")
```

### Create Product with Image

```python
import requests

token = "your_token"
headers = {"Authorization": f"Bearer {token}"}

# Using multipart form data for file upload
with open('product_image.jpg', 'rb') as img:
    files = {'image': img}
    data = {
        'name': 'Fresh Tomato',
        'description': 'Farm fresh',
        'category': 1,
        'base_price': 45.00,
        'discount_price': 39.99,
        'unit': 'kg',
        'stock_quantity': 100,
        'is_active': True
    }
    
    response = requests.post(
        'http://localhost:8000/api/products',
        headers=headers,
        files=files,
        data=data
    )
    
    print(response.json())
```

### Update Product Stock

```python
import requests

token = "your_token"
product_id = 1
headers = {"Authorization": f"Bearer {token}"}

# Reduce stock after sale
data = {"stock_quantity": 485}
response = requests.patch(
    f'http://localhost:8000/api/products/{product_id}',
    json=data,
    headers=headers
)

print(response.json())
```

### Search with Filters

```python
import requests

params = {
    'search': 'apple',          # Search term
    'category': 1,              # Category ID
    'is_active': True,          # Only active
    'ordering': '-rating',      # Sort by rating
    'page': 1,                  # Page number
    'page_size': 20             # Items per page
}

response = requests.get(
    'http://localhost:8000/api/products',
    params=params
)

data = response.json()
print(f"Found {data['count']} products")
print(f"Page {data['next']} available" if data['next'] else "No more pages")

for product in data['results']:
    print(f"- {product['name']}: ₹{product['current_price']}")
```

---

## Admin Operations

### Access Django Admin

1. Go to: `http://localhost:8000/admin/`
2. Login with superuser credentials
3. Navigate to **Categories** or **Products** section

### Bulk Operations in Admin

- Activate/deactivate products
- Clear discounts
- View product statistics
- Manage categories
- Search and filter

---

## Testing Scenarios

### Scenario 1: Create and Update Product

```python
import requests
import json

BASE_URL = "http://localhost:8000/api"
TOKEN = "your_access_token"
headers = {"Authorization": f"Bearer {TOKEN}"}

# 1. Create product
create_data = {
    "name": "Organic Banana",
    "description": "Fresh yellow bananas",
    "category": 2,
    "base_price": 80.00,
    "discount_price": 65.00,
    "unit": "dozen",
    "stock_quantity": 200,
    "is_active": True
}

response = requests.post(f"{BASE_URL}/products", json=create_data, headers=headers)
assert response.status_code == 201, f"Failed: {response.json()}"
product = response.json()
product_id = product['id']
print(f"✓ Created product: {product_id}")

# 2. Update discount
update_data = {"discount_price": 60.00}
response = requests.patch(f"{BASE_URL}/products/{product_id}", json=update_data, headers=headers)
assert response.status_code == 200
print(f"✓ Updated discount: {response.json()['discount_percentage']}%")

# 3. Fetch product
response = requests.get(f"{BASE_URL}/products/{product_id}", headers=headers)
assert response.status_code == 200
product = response.json()
print(f"✓ Product details: {product['name']} - ₹{product['current_price']}")
```

### Scenario 2: Search and Filter

```python
import requests

BASE_URL = "http://localhost:8000/api"

# Search for all fruits
response = requests.get(f"{BASE_URL}/products", params={'search': 'fruit'})
assert response.status_code == 200
print(f"✓ Found {response.json()['count']} fruits")

# Get products in category 1
response = requests.get(f"{BASE_URL}/products", params={'category': 1})
assert response.status_code == 200
print(f"✓ Found {response.json()['count']} products in category 1")

# Get out of stock items
response = requests.get(f"{BASE_URL}/products", params={'search': 'stock'})
assert response.status_code == 200
out_of_stock = [p for p in response.json()['results'] if not p['is_in_stock']]
print(f"✓ {len(out_of_stock)} items out of stock")
```

### Scenario 3: Permission Check

```python
import requests

BASE_URL = "http://localhost:8000/api"
TOKEN_CUSTOMER = "customer_token"  # Non-shopkeeper
TOKEN_SHOPKEEPER = "shopkeeper_token"

# Try to create as customer (should fail)
data = {
    "name": "Test",
    "description": "Test product",
    "category": 1,
    "base_price": 100,
    "stock_quantity": 10,
    "is_active": True
}

response = requests.post(
    f"{BASE_URL}/products",
    json=data,
    headers={"Authorization": f"Bearer {TOKEN_CUSTOMER}"}
)
assert response.status_code == 403, "Customer should not create products"
print("✓ Customer creation blocked (403)")

# Create as shopkeeper (should succeed)
response = requests.post(
    f"{BASE_URL}/products",
    json=data,
    headers={"Authorization": f"Bearer {TOKEN_SHOPKEEPER}"}
)
assert response.status_code == 201, "Shopkeeper should create products"
print("✓ Shopkeeper creation succeeded (201)")
```

---

## Troubleshooting

### Product Creation Fails with 400

**Check**: Validation errors in response

```python
response = requests.post(...)
if response.status_code == 400:
    print(response.json())
    # Common issues:
    # - discount_price >= base_price
    # - negative stock_quantity
    # - missing required fields
    # - invalid category ID
```

### Getting 403 Forbidden

**Check**: User role and shop ownership

```python
# Verify user is shopkeeper
user_response = requests.get(
    'http://localhost:8000/api/auth/verify-otp',
    json={'phone_number': '+919876543210', 'otp': '123456'}
)
user_data = user_response.json()['user']
print(f"User role: {user_data['role']}")  # Must be 'SHOPKEEPER'

# Verify shop profile exists
if user_data['role'] == 'SHOPKEEPER':
    print("Shop profile should exist for this user")
```

### Product Image Not Uploading

**Use**: Multipart form data, not JSON

```python
# WRONG - This won't work
requests.post(url, json={'image': image_base64})

# CORRECT - Use files parameter
with open('image.jpg', 'rb') as img:
    requests.post(
        url,
        files={'image': img},
        data={'name': 'Product'}
    )
```

### 429 Too Many Requests

**Solution**: Implement retry logic

```python
import time
import requests

for attempt in range(3):
    response = requests.get(url)
    if response.status_code == 429:
        wait_time = 2 ** attempt  # Exponential backoff
        print(f"Rate limited, waiting {wait_time}s...")
        time.sleep(wait_time)
        continue
    break

print(response.json())
```

---

## Performance Tips

### 1. Pagination

```python
# Get only 20 items per page
params = {
    'page': 1,
    'page_size': 20  # Default, max 100
}

response = requests.get('http://localhost:8000/api/products', params=params)
data = response.json()

# Check for next page
if data['next']:
    print(f"Load more from: {data['next']}")
```

### 2. Selective Filtering

```python
# Get only what you need
params = {
    'category': 1,  # Pre-filter
    'page_size': 50
}
# This is much faster than getting all then filtering in client
```

### 3. Batch Operations

```python
import concurrent.futures

# Create multiple products in parallel
products_data = [
    {'name': 'Product 1', 'base_price': 100, ...},
    {'name': 'Product 2', 'base_price': 200, ...},
]

def create_product(data):
    return requests.post(
        'http://localhost:8000/api/products',
        json=data,
        headers=headers
    )

with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
    responses = executor.map(create_product, products_data)
    results = [r.json() for r in responses]
```

---

## API Response Examples

### List Response Format

```json
{
  "count": 156,
  "next": "http://localhost:8000/api/products?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "name": "Fresh Apple",
      "current_price": 99.00,
      "discount_percentage": 17.5,
      "is_in_stock": true,
      ...
    }
  ]
}
```

### Detail Response Format

```json
{
  "id": 1,
  "name": "Fresh Apple",
  "shop_id": 5,
  "shop_name": "Fresh Fruits Hub",
  "category_id": 1,
  "category_name": "Groceries",
  "base_price": "120.00",
  "discount_price": "99.00",
  "current_price": "99.00",
  "discount_percentage": 17.5,
  "stock_quantity": 250,
  "is_in_stock": true,
  "rating": 4.5,
  "total_sold": 1250,
  "created_at": "2024-01-15T10:30:00Z"
}
```

---

## Resources

- Full API Docs: `PRODUCT_API.md`
- Model Details: `MODELS.md`
- Implementation Guide: `PRODUCT_IMPLEMENTATION.md`
- Auth Documentation: `AUTH_API.md`

---

## Support

For issues or questions:
1. Check troubleshooting section above
2. Review API documentation
3. Check Django logs in container: `docker logs qabifly_backend`
4. Run admin checks: `python manage.py check`

---

**Version**: 1.0.0  
**Last Updated**: January 19, 2024
