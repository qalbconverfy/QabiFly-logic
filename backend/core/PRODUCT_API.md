# QabiFly Product Inventory API Documentation

## Overview

The Product Inventory API enables shopkeepers to manage their product catalog and allows customers to browse and search products across all shops. This API provides comprehensive CRUD operations with role-based access control and advanced filtering capabilities.

### Key Features

- **Multi-role access control**: Shopkeepers manage their products, users view products
- **Advanced filtering**: Filter by category, shop, active status, and more
- **Full-text search**: Search products by name, description, and shop
- **Pricing flexibility**: Support for base price and discount pricing
- **Inventory management**: Track stock quantities and auto-calculate discounts
- **Rating system**: Products maintain ratings and review counts
- **Pagination**: Efficient list retrieval with page-size control

---

## Table of Contents

1. [Authentication](#authentication)
2. [Endpoints](#endpoints)
   - [Categories](#categories)
   - [Products](#products)
3. [Request/Response Examples](#requestresponse-examples)
4. [Error Handling](#error-handling)
5. [Implementation Examples](#implementation-examples)
6. [Production Deployment](#production-deployment)
7. [Troubleshooting](#troubleshooting)

---

## Authentication

All endpoints except **Categories** require authentication using JWT tokens obtained from the authentication API.

### Required Headers

```
Authorization: Bearer <ACCESS_TOKEN>
Content-Type: application/json
```

### User Roles

- **CUSTOMER**: Can view all products
- **SHOPKEEPER**: Can view products and manage their own products
- **DELIVERY_BOY**: Can view products
- **ADMIN**: Can view and manage all products

---

## Endpoints

### Categories

#### 1. List All Categories

**GET** `/api/categories`

List all active product categories with product counts.

**Query Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| `search` | string | Search categories by name or description |
| `ordering` | string | Order by field (name, created_at, -name, -created_at) |
| `page` | integer | Page number (default: 1) |
| `page_size` | integer | Items per page (default: 20, max: 100) |

**Response (200 OK)**

```json
{
  "count": 25,
  "next": "http://api.example.com/api/categories?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "name": "Groceries",
      "slug": "groceries",
      "description": "Fresh vegetables, fruits, and grains",
      "icon": "https://storage.example.com/categories/groceries.png",
      "is_active": true,
      "product_count": 45,
      "created_at": "2024-01-15T10:30:00Z"
    },
    {
      "id": 2,
      "name": "Electronics",
      "slug": "electronics",
      "description": "Mobile phones, laptops, and accessories",
      "icon": "https://storage.example.com/categories/electronics.png",
      "is_active": true,
      "product_count": 32,
      "created_at": "2024-01-15T11:00:00Z"
    }
  ]
}
```

#### 2. Retrieve Single Category

**GET** `/api/categories/<slug>`

Retrieve details of a single category by slug.

**Response (200 OK)**

```json
{
  "id": 1,
  "name": "Groceries",
  "slug": "groceries",
  "description": "Fresh vegetables, fruits, and grains",
  "icon": "https://storage.example.com/categories/groceries.png",
  "is_active": true,
  "product_count": 45,
  "created_at": "2024-01-15T10:30:00Z"
}
```

---

### Products

#### 1. List All Products

**GET** `/api/products`

List all active products with filtering and search capabilities.

**Authentication**: Not required (but queries filtered by shop for shopkeepers)

**Query Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| `category` | integer | Filter by category ID |
| `shop` | integer | Filter by shop ID |
| `is_active` | boolean | Filter by active status |
| `search` | string | Full-text search (name, description, shop name) |
| `ordering` | string | Order by field (created_at, base_price, rating, etc.) |
| `page` | integer | Page number (default: 1) |
| `page_size` | integer | Items per page (default: 20, max: 100) |

**Request Example**

```bash
curl -X GET "http://localhost:8000/api/products?category=1&search=apple&ordering=-created_at" \
  -H "Authorization: Bearer <ACCESS_TOKEN>"
```

**Response (200 OK)**

```json
{
  "count": 156,
  "next": "http://api.example.com/api/products?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "name": "Fresh Apple",
      "description": "Organic red apples from Himachal",
      "shop_name": "Fresh Fruits Hub",
      "category_name": "Groceries",
      "base_price": "120.00",
      "discount_price": "99.00",
      "current_price": 99.0,
      "discount_percentage": 17.5,
      "unit": "kg",
      "image": "https://storage.example.com/products/apple.jpg",
      "stock_quantity": 250,
      "is_in_stock": true,
      "rating": 4.5,
      "total_reviews": 48,
      "total_sold": 1250,
      "is_active": true,
      "created_at": "2024-01-15T10:30:00Z"
    },
    {
      "id": 2,
      "name": "Green Apple",
      "description": "Imported green apples",
      "shop_name": "Fresh Fruits Hub",
      "category_name": "Groceries",
      "base_price": "150.00",
      "discount_price": null,
      "current_price": 150.0,
      "discount_percentage": 0,
      "unit": "kg",
      "image": "https://storage.example.com/products/green-apple.jpg",
      "stock_quantity": 180,
      "is_in_stock": true,
      "rating": 4.8,
      "total_reviews": 52,
      "total_sold": 890,
      "is_active": true,
      "created_at": "2024-01-16T08:15:00Z"
    }
  ]
}
```

#### 2. Retrieve Single Product

**GET** `/api/products/<id>`

Get full details of a single product.

**Response (200 OK)**

```json
{
  "id": 1,
  "name": "Fresh Apple",
  "description": "Organic red apples from Himachal",
  "shop_id": 5,
  "shop_name": "Fresh Fruits Hub",
  "shop_phone": "+919876543210",
  "shop_type": "grocery",
  "category_id": 1,
  "category_name": "Groceries",
  "base_price": "120.00",
  "discount_price": "99.00",
  "current_price": "99.00",
  "discount_percentage": 17.5,
  "unit": "kg",
  "image": "https://storage.example.com/products/apple.jpg",
  "stock_quantity": 250,
  "is_in_stock": true,
  "rating": 4.5,
  "total_reviews": 48,
  "total_sold": 1250,
  "is_active": true,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-18T14:22:15Z"
}
```

#### 3. Create Product

**POST** `/api/products`

Create a new product. Only shopkeepers can create products.

**Authentication**: Required (JWT token)
**Authorization**: Must be a shopkeeper

**Request Body**

```json
{
  "name": "Fresh Tomato",
  "description": "Farm-fresh red tomatoes",
  "category": 1,
  "base_price": 45.00,
  "discount_price": 39.99,
  "unit": "kg",
  "stock_quantity": 500,
  "image": "<base64_encoded_image_or_file_upload>",
  "is_active": true
}
```

**Request Example (Python)**

```python
import requests
from requests.auth import HTTPBearerAuth

url = "http://localhost:8000/api/products"
headers = {
    "Authorization": f"Bearer {access_token}",
    "Content-Type": "application/json"
}

data = {
    "name": "Fresh Tomato",
    "description": "Farm-fresh red tomatoes",
    "category": 1,
    "base_price": 45.00,
    "discount_price": 39.99,
    "unit": "kg",
    "stock_quantity": 500,
    "is_active": True
}

response = requests.post(url, json=data, headers=headers)
print(response.json())
```

**Response (201 Created)**

```json
{
  "id": 156,
  "name": "Fresh Tomato",
  "description": "Farm-fresh red tomatoes",
  "shop_id": 5,
  "shop_name": "Fresh Fruits Hub",
  "shop_phone": "+919876543210",
  "shop_type": "grocery",
  "category_id": 1,
  "category_name": "Groceries",
  "base_price": "45.00",
  "discount_price": "39.99",
  "current_price": "39.99",
  "discount_percentage": 11.13,
  "unit": "kg",
  "image": "https://storage.example.com/products/tomato-156.jpg",
  "stock_quantity": 500,
  "is_in_stock": true,
  "rating": 0.0,
  "total_reviews": 0,
  "total_sold": 0,
  "is_active": true,
  "created_at": "2024-01-19T09:15:30Z",
  "updated_at": "2024-01-19T09:15:30Z"
}
```

#### 4. Update Product

**PUT** `/api/products/<id>`

Update an entire product. Only the shopkeeper owner can update.

**Request Body**

```json
{
  "name": "Fresh Tomato - Updated",
  "description": "Premium farm-fresh red tomatoes",
  "category": 1,
  "base_price": 50.00,
  "discount_price": 42.50,
  "unit": "kg",
  "stock_quantity": 450,
  "is_active": true
}
```

**Response (200 OK)**

```json
{
  "id": 156,
  "name": "Fresh Tomato - Updated",
  "description": "Premium farm-fresh red tomatoes",
  "shop_id": 5,
  "shop_name": "Fresh Fruits Hub",
  "shop_phone": "+919876543210",
  "shop_type": "grocery",
  "category_id": 1,
  "category_name": "Groceries",
  "base_price": "50.00",
  "discount_price": "42.50",
  "current_price": "42.50",
  "discount_percentage": 15.0,
  "unit": "kg",
  "image": "https://storage.example.com/products/tomato-156.jpg",
  "stock_quantity": 450,
  "is_in_stock": true,
  "rating": 0.0,
  "total_reviews": 0,
  "total_sold": 0,
  "is_active": true,
  "created_at": "2024-01-19T09:15:30Z",
  "updated_at": "2024-01-19T10:22:45Z"
}
```

#### 5. Partial Update Product

**PATCH** `/api/products/<id>`

Partially update a product (update specific fields).

**Request Body**

```json
{
  "discount_price": 40.00,
  "stock_quantity": 400
}
```

**Response (200 OK)**

```json
{
  "id": 156,
  "name": "Fresh Tomato",
  "description": "Farm-fresh red tomatoes",
  "shop_id": 5,
  "shop_name": "Fresh Fruits Hub",
  "shop_phone": "+919876543210",
  "shop_type": "grocery",
  "category_id": 1,
  "category_name": "Groceries",
  "base_price": "50.00",
  "discount_price": "40.00",
  "current_price": "40.00",
  "discount_percentage": 20.0,
  "unit": "kg",
  "image": "https://storage.example.com/products/tomato-156.jpg",
  "stock_quantity": 400,
  "is_in_stock": true,
  "rating": 0.0,
  "total_reviews": 0,
  "total_sold": 0,
  "is_active": true,
  "created_at": "2024-01-19T09:15:30Z",
  "updated_at": "2024-01-19T10:30:00Z"
}
```

#### 6. Delete Product

**DELETE** `/api/products/<id>`

Delete (soft-delete) a product. The product is marked as inactive.

**Response (204 No Content)**

No response body returned.

---

## Request/Response Examples

### Example 1: Create Product with Image Upload

**Python**

```python
import requests

url = "http://localhost:8000/api/products"
headers = {
    "Authorization": f"Bearer {access_token}"
}

# Use multipart/form-data for file upload
files = {
    'image': open('tomato.jpg', 'rb')
}

data = {
    "name": "Fresh Tomato",
    "description": "Farm-fresh red tomatoes",
    "category": 1,
    "base_price": 45.00,
    "discount_price": 39.99,
    "unit": "kg",
    "stock_quantity": 500,
    "is_active": True
}

response = requests.post(url, data=data, files=files, headers=headers)
print(response.json())
```

**JavaScript**

```javascript
const formData = new FormData();
formData.append('name', 'Fresh Tomato');
formData.append('description', 'Farm-fresh red tomatoes');
formData.append('category', 1);
formData.append('base_price', 45.00);
formData.append('discount_price', 39.99);
formData.append('unit', 'kg');
formData.append('stock_quantity', 500);
formData.append('image', document.getElementById('imageFile').files[0]);
formData.append('is_active', true);

fetch('http://localhost:8000/api/products', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${accessToken}`
  },
  body: formData
})
.then(response => response.json())
.then(data => console.log(data));
```

### Example 2: Search Products

**cURL**

```bash
# Search for apples in groceries category
curl -X GET "http://localhost:8000/api/products?category=1&search=apple&ordering=-rating" \
  -H "Authorization: Bearer <ACCESS_TOKEN>"

# Pagination with page size
curl -X GET "http://localhost:8000/api/products?page=2&page_size=50" \
  -H "Authorization: Bearer <ACCESS_TOKEN>"
```

### Example 3: Update Stock Quantity

**Python**

```python
import requests

product_id = 156
url = f"http://localhost:8000/api/products/{product_id}"

headers = {
    "Authorization": f"Bearer {access_token}",
    "Content-Type": "application/json"
}

data = {
    "stock_quantity": 300  # Only update stock
}

response = requests.patch(url, json=data, headers=headers)
print(response.json())
```

---

## Error Handling

### Common Error Responses

#### 400 Bad Request

Invalid input data.

```json
{
  "name": ["This field is required."],
  "base_price": ["Base price must be greater than 0."],
  "discount_price": ["Discount price must be less than base price."]
}
```

#### 401 Unauthorized

Missing or invalid authentication token.

```json
{
  "detail": "Authentication credentials were not provided."
}
```

#### 403 Forbidden

User doesn't have permission to perform the action.

```json
{
  "detail": "You do not have permission to perform this action."
}
```

#### 404 Not Found

Product or category not found.

```json
{
  "detail": "Not found."
}
```

#### 429 Too Many Requests

Rate limiting exceeded.

```json
{
  "detail": "Request was throttled. Expected available in 60 seconds."
}
```

---

## Implementation Examples

### Example 1: Shopkeeper Creating Products in Bulk

**Python**

```python
import requests
import csv

access_token = "your_access_token_here"
headers = {
    "Authorization": f"Bearer {access_token}",
    "Content-Type": "application/json"
}

# Read products from CSV and create them
with open('products.csv', 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        data = {
            "name": row['name'],
            "description": row['description'],
            "category": int(row['category_id']),
            "base_price": float(row['base_price']),
            "discount_price": float(row['discount_price']) if row['discount_price'] else None,
            "unit": row['unit'],
            "stock_quantity": int(row['stock_quantity']),
            "is_active": row['is_active'].lower() == 'true'
        }
        
        response = requests.post(
            "http://localhost:8000/api/products",
            json=data,
            headers=headers
        )
        
        if response.status_code == 201:
            print(f"✓ Created: {data['name']}")
        else:
            print(f"✗ Failed: {data['name']}")
            print(response.json())
```

### Example 2: Customer Searching Products

**JavaScript**

```javascript
class ProductAPI {
  constructor(baseUrl = 'http://localhost:8000/api') {
    this.baseUrl = baseUrl;
  }

  async searchProducts(query, category = null, page = 1) {
    let url = `${this.baseUrl}/products?search=${query}&page=${page}`;
    
    if (category) {
      url += `&category=${category}`;
    }

    const response = await fetch(url);
    return response.json();
  }

  async getProductDetail(productId) {
    const response = await fetch(`${this.baseUrl}/products/${productId}`);
    return response.json();
  }

  async getCategories() {
    const response = await fetch(`${this.baseUrl}/categories`);
    return response.json();
  }
}

// Usage
const api = new ProductAPI();

// Search for apples
api.searchProducts('apple', category=1).then(data => {
  console.log(`Found ${data.count} products`);
  data.results.forEach(product => {
    console.log(`${product.name}: ₹${product.current_price}`);
  });
});

// Get all categories
api.getCategories().then(data => {
  console.log('Available categories:', data.results);
});
```

---

## Production Deployment

### Environment Variables

```bash
# .env
DATABASE_URL=postgresql://user:password@host:5432/qabifly
REDIS_URL=redis://:password@host:6379
DEBUG=False
ALLOWED_HOSTS=api.qabifly.com,www.qabifly.com
```

### Security Checklist

- [ ] Enable HTTPS (SSL/TLS)
- [ ] Set `DEBUG=False` in settings
- [ ] Use strong `SECRET_KEY`
- [ ] Configure `ALLOWED_HOSTS` properly
- [ ] Enable CSRF protection
- [ ] Set secure cookie flags (HttpOnly, Secure, SameSite)
- [ ] Enable rate limiting on all endpoints
- [ ] Use environment variables for secrets
- [ ] Set up proper logging and monitoring
- [ ] Regular database backups
- [ ] Test all error scenarios

### Performance Optimization

```python
# Django settings.py
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': os.getenv('REDIS_URL'),
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
            'SOCKET_CONNECT_TIMEOUT': 5,
            'SOCKET_TIMEOUT': 5,
            'COMPRESSOR': 'django_redis.compressors.zlib.ZlibCompressor',
            'PARSER': 'redis.connection.HiredisParser',
            'CONNECTION_POOL_CLASS_KWARGS': {
                'max_connections': 50,
                'retry_on_timeout': True,
            }
        }
    }
}

# Database connection pooling
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'CONN_MAX_AGE': 600,
        'OPTIONS': {
            'connect_timeout': 10,
        }
    }
}
```

---

## Troubleshooting

### Issue: 403 Forbidden on Product Create

**Cause**: User is not a shopkeeper

**Solution**:
1. Ensure user account has role set to 'SHOPKEEPER'
2. Ensure ShopProfile exists for the user
3. Check user authentication status with `/api/auth/verify-otp` first

### Issue: Discount Percentage Shows 0

**Cause**: No discount_price set or discount_price ≥ base_price

**Solution**:
1. Set discount_price < base_price
2. Both prices must be positive
3. Check response for validation errors

### Issue: Image Not Uploading

**Cause**: Wrong content type or missing file

**Solution**:
1. Use `multipart/form-data` for file uploads, not JSON
2. Set `files` parameter in requests, not `json`
3. Ensure image file is valid format (JPEG, PNG)

### Issue: 429 Too Many Requests

**Cause**: Rate limiting exceeded

**Solution**:
1. Default: 1000 requests/hour for authenticated users
2. Wait before retrying
3. Implement exponential backoff in client code

### Debugging

Enable verbose logging in settings.py:

```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '[{levelname}] {asctime} {module} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'DEBUG',
    },
}
```

---

## Related Documentation

- [Authentication API](./AUTH_API.md)
- [Models Documentation](./MODELS.md)
- [Django Settings](../qabifly/settings.py)
- [DRF Serializers](./serializers.py)

---

**Last Updated**: 2024-01-19
**API Version**: 1.0.0
**Status**: Production Ready
