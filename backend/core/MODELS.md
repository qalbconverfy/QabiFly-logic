# QabiFly Core Models Documentation

## Overview

The core models form the foundation of the QabiFly platform, supporting the multi-role user system and their associated data.

---

## Models

### 1. CustomUser (Base User Model)

**Purpose:** Central user model supporting multiple roles

**Roles:**
- BUYER - Purchases products from shops
- SHOPKEEPER - Sells products through their shop
- DELIVERY_BOY - Delivers orders to customers
- ADMIN - Platform administrator
- GUEST - Browsing without account

**Key Fields:**
- `phone_number` (CharField, unique) - Primary login identifier
- `email` (EmailField, optional) - For communication
- `full_name` (CharField) - User's full name
- `role` (CharField, choices) - User's role on platform
- `is_active` (BooleanField) - Account active status
- `is_phone_verified` (BooleanField) - OTP verification status
- `created_at`, `updated_at` (DateTimeField) - Timestamps

**Methods:**
- `update_last_login()` - Updates login timestamp
- `mark_phone_verified()` - Marks phone as verified
- `is_buyer`, `is_shopkeeper`, etc. - Role checking properties

---

### 2. ShopProfile

**Purpose:** Manages shopkeeper business information and location

**Related To:** CustomUser (OneToOne, SHOPKEEPER role only)

**Key Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `user` | OneToOneField | Reference to CustomUser (shopkeeper) |
| `shop_name` | CharField(255) | Name of the shop |
| `shop_type` | CharField(50) | Shop category (GROCERY, PHARMACY, etc.) |
| `description` | TextField | Shop description/about |
| `address` | TextField | Complete shop address |
| `latitude` | DecimalField | Shop location latitude |
| `longitude` | DecimalField | Shop location longitude |
| `is_verified` | BooleanField | Admin verification status |
| `is_active` | BooleanField | Shop operational status |
| `rating` | DecimalField(3,2) | Average shop rating (0-5) |
| `total_reviews` | IntegerField | Total review count |
| `created_at` | DateTimeField | Creation timestamp |
| `updated_at` | DateTimeField | Last update timestamp |

**Shop Types:**
```python
GROCERY, PHARMACY, EDUCATION, ELECTRONICS, CLOTHING, RESTAURANT,
DAIRY, AGRICULTURE, HARDWARE, BEAUTY, MOBILE, FURNITURE, SPORTS,
TOYS, GIFTS, STATIONERY, BAKERY, MEAT, FISH, VEGETABLES, OTHER
```

**Methods:**
- `get_distance_from_point(lat, lng)` - Calculate distance from coordinates (km)

**Database Indexes:**
- user
- shop_type
- is_verified
- is_active
- latitude + longitude

**Example Usage:**

```python
from core.models import CustomUser, ShopProfile
from decimal import Decimal

# Create shopkeeper user
shopkeeper = CustomUser.objects.create_user(
    phone_number="+919876543210",
    full_name="Rajesh Kumar",
    role='SHOPKEEPER'
)

# Create shop profile
shop = ShopProfile.objects.create(
    user=shopkeeper,
    shop_name="Rajesh's Grocery Store",
    shop_type='GROCERY',
    address="123 Main St, Market Area",
    latitude=Decimal('28.6139'),
    longitude=Decimal('77.2090'),
    description="Fresh groceries and daily needs"
)

# Access shop through user
print(shopkeeper.shop_profile.shop_name)

# Calculate distance to user location
distance = shop.get_distance_from_point(28.6200, 77.2150)
print(f"Distance: {distance} km")

# Verify shop (admin action)
shop.is_verified = True
shop.save()
```

---

### 3. DeliveryProfile

**Purpose:** Manages delivery boy tracking and availability

**Related To:** CustomUser (OneToOne, DELIVERY_BOY role only)

**Key Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `user` | OneToOneField | Reference to CustomUser (delivery boy) |
| `vehicle_type` | CharField(50) | Type of delivery vehicle |
| `vehicle_number` | CharField(20) | Vehicle registration plate |
| `current_latitude` | DecimalField | Current location latitude |
| `current_longitude` | DecimalField | Current location longitude |
| `is_available` | BooleanField | Availability for orders |
| `total_deliveries` | IntegerField | Completed delivery count |
| `rating` | DecimalField(3,2) | Average delivery rating (0-5) |
| `total_reviews` | IntegerField | Total review count |
| `total_earnings` | DecimalField(10,2) | Total earnings from deliveries |
| `created_at` | DateTimeField | Creation timestamp |
| `updated_at` | DateTimeField | Last update timestamp |

**Vehicle Types:**
```python
BICYCLE, MOTORCYCLE, AUTO, CAR, VAN, WALKING
```

**Methods:**
- `update_location(latitude, longitude)` - Update current GPS location
- `set_available()` - Mark as available
- `set_unavailable()` - Mark as unavailable

**Database Indexes:**
- user
- is_available
- latitude + longitude

**Example Usage:**

```python
from core.models import CustomUser, DeliveryProfile
from decimal import Decimal

# Create delivery boy user
delivery_boy = CustomUser.objects.create_user(
    phone_number="+918765432109",
    full_name="Amit Singh",
    role='DELIVERY_BOY'
)

# Create delivery profile
profile = DeliveryProfile.objects.create(
    user=delivery_boy,
    vehicle_type='MOTORCYCLE',
    vehicle_number='DL-01-AB-1234'
)

# Update location (from GPS)
profile.update_location(
    latitude=Decimal('28.6250'),
    longitude=Decimal('77.2100')
)

# Set available for orders
profile.set_available()

# Later, set unavailable
profile.set_unavailable()

# Access through user
print(delivery_boy.delivery_profile.is_available)

# Fetch all available delivery boys
available_boys = DeliveryProfile.objects.filter(is_available=True)
```

---

### 4. UserWallet

**Purpose:** Manages financial balance for all users

**Related To:** CustomUser (OneToOne, all roles)

**Key Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `user` | OneToOneField | Reference to CustomUser |
| `balance` | DecimalField(12,2) | Current wallet balance |
| `is_active` | BooleanField | Wallet active status |
| `total_credited` | DecimalField(12,2) | Total amount received |
| `total_debited` | DecimalField(12,2) | Total amount spent |
| `created_at` | DateTimeField | Creation timestamp |
| `updated_at` | DateTimeField | Last update timestamp |

**Methods:**
- `add_balance(amount, description)` - Add money to wallet
- `deduct_balance(amount, description)` - Deduct money (returns bool)
- `get_balance()` - Get current balance
- `activate()` - Activate wallet
- `deactivate()` - Deactivate wallet

**Database Indexes:**
- user
- is_active

**Example Usage:**

```python
from core.models import CustomUser, UserWallet
from decimal import Decimal

# Get buyer user
buyer = CustomUser.objects.get(phone_number="+919876543210")

# Access wallet
wallet = buyer.wallet

# Add balance (customer recharge)
wallet.add_balance(
    Decimal('500.00'),
    description='Customer recharge'
)

# Deduct balance (purchase order)
if wallet.deduct_balance(Decimal('250.00')):
    print("Payment successful")
else:
    print("Insufficient balance")

# Check current balance
print(f"Balance: ₹{wallet.get_balance()}")

# View transaction summary
print(f"Total Credited: ₹{wallet.total_credited}")
print(f"Total Debited: ₹{wallet.total_debited}")

# Deactivate wallet (if needed)
wallet.deactivate()
```

---

## Model Relationships Diagram

```
CustomUser (Base)
    ├── ShopProfile (1-to-1, Shopkeeper only)
    ├── DeliveryProfile (1-to-1, Delivery Boy only)
    └── UserWallet (1-to-1, All users)
```

---

## Admin Interface Features

### ShopProfileAdmin
- **List View:** Shop name, owner phone, type, verification status, rating
- **Filters:** Shop type, verification, active status, rating
- **Search:** Shop name, owner phone, address
- **Actions:** Verify/unverify shops, activate/deactivate
- **Read-only:** Coordinates, rating, review count, timestamps

### DeliveryProfileAdmin
- **List View:** Delivery boy name, phone, vehicle, availability, deliveries, rating, earnings
- **Filters:** Vehicle type, availability, rating
- **Search:** Phone, name, vehicle number
- **Actions:** Mark as available/unavailable
- **Read-only:** Current location, performance stats, earnings

### UserWalletAdmin
- **List View:** Phone, user name, balance, status, credited, debited
- **Filters:** Active status, creation date
- **Search:** Phone, name
- **Actions:** Activate/deactivate wallets
- **Ordered by:** Balance (highest first)

---

## Database Queries

### Find nearby shops
```python
from django.db.models import F
from django.contrib.gis.measure import Distance
from decimal import Decimal

# Get shops within 2km radius
user_lat = Decimal('28.6139')
user_lng = Decimal('77.2090')

shops = ShopProfile.objects.filter(
    is_verified=True,
    is_active=True
)

# Filter manually (without GIS)
nearby_shops = [
    shop for shop in shops
    if shop.get_distance_from_point(user_lat, user_lng) <= 2
]
```

### Find available delivery boys
```python
available_delivery = DeliveryProfile.objects.filter(
    is_available=True
).select_related('user').order_by('-rating')
```

### Get wallet summary for user
```python
user = CustomUser.objects.get(phone_number="+919876543210")
wallet = user.wallet
print(f"Balance: ₹{wallet.balance}")
print(f"Active: {wallet.is_active}")
```

### Get all shops by type
```python
grocery_shops = ShopProfile.objects.filter(
    shop_type='GROCERY',
    is_verified=True
).select_related('user')
```

### Get delivery statistics
```python
delivery = user.delivery_profile
print(f"Total Deliveries: {delivery.total_deliveries}")
print(f"Rating: {delivery.rating}/5")
print(f"Total Earnings: ₹{delivery.total_earnings}")
```

---

## Migration Commands

```bash
# Create migrations
docker-compose exec backend python manage.py makemigrations

# Apply migrations
docker-compose exec backend python manage.py migrate

# Check migration status
docker-compose exec backend python manage.py showmigrations
```

---

## Performance Considerations

### Indexes
All models have database indexes on frequently queried fields:
- User lookups (phone_number)
- Role-based filtering
- Location queries (latitude, longitude)
- Availability status

### Query Optimization
```python
# Good - Use select_related for OneToOne
shops = ShopProfile.objects.select_related('user')

# Bad - Causes N+1 queries
shops = ShopProfile.objects.all()
for shop in shops:
    print(shop.user.full_name)  # Extra query!
```

### Connection Pooling
Models work with PostgreSQL connection pooling configured in settings.

---

## Data Validation

### Phone Number
- Format: +country_code followed by 9-15 digits
- Example: +919876543210
- Regex: `^\+?1?\d{9,15}$`

### Coordinates (Latitude/Longitude)
- Max digits: 9
- Decimal places: 6
- Range: -90 to 90 (lat), -180 to 180 (lng)
- Example: 28.613900, 77.209000

### Ratings
- Max value: 5.00
- Min value: 0.00
- Decimal places: 2

### Monetary Values
- Max digits: 12
- Decimal places: 2
- Max value: 9,999,999,999.99

---

## API Integration Example

### Create Shopkeeper Account
```python
from rest_framework import status
from rest_framework.response import Response
from core.models import CustomUser, ShopProfile

def create_shop(request):
    data = request.data
    
    # Create user
    user = CustomUser.objects.create_user(
        phone_number=data['phone_number'],
        full_name=data['full_name'],
        role='SHOPKEEPER'
    )
    
    # Create shop profile
    shop = ShopProfile.objects.create(
        user=user,
        shop_name=data['shop_name'],
        shop_type=data['shop_type'],
        address=data['address'],
        latitude=data['latitude'],
        longitude=data['longitude'],
        description=data.get('description', '')
    )
    
    return Response({
        'shop_id': shop.id,
        'message': 'Shop created successfully'
    }, status=status.HTTP_201_CREATED)
```

---

## Common Patterns

### Create wallet on user signup
```python
from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=CustomUser)
def create_user_wallet(sender, instance, created, **kwargs):
    if created:
        UserWallet.objects.create(user=instance)
```

### Update delivery location
```python
# In view or task
delivery = user.delivery_profile
delivery.update_location(
    latitude=gps_data['lat'],
    longitude=gps_data['lng']
)
```

### Process wallet transaction
```python
def process_payment(user, amount):
    wallet = user.wallet
    if wallet.is_active and wallet.deduct_balance(amount):
        # Process payment
        return True
    return False
```

---

**Last Updated:** May 2026
**Version:** 1.0.0
