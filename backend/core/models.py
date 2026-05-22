from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.utils import timezone
from django.core.validators import RegexValidator
from .managers import CustomUserManager


class CustomUser(AbstractBaseUser, PermissionsMixin):
    """
    Custom user model using phone_number as the unique identifier.
    Supports multi-role system: BUYER, SHOPKEEPER, DELIVERY_BOY, ADMIN, GUEST.
    """

    ROLE_CHOICES = [
        ('BUYER', 'Buyer'),
        ('SHOPKEEPER', 'Shopkeeper'),
        ('DELIVERY_BOY', 'Delivery Boy'),
        ('ADMIN', 'Administrator'),
        ('GUEST', 'Guest'),
    ]

    # Phone number validation regex (international format)
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message='Phone number must be entered in format: +999999999. Up to 15 digits allowed.',
        code='invalid_phone'
    )

    # ========================================================================
    # Core Fields
    # ========================================================================

    email = models.EmailField(
        unique=True,
        db_index=True,
        help_text='User email address (unique identifier for authentication)'
    )

    phone_number = models.CharField(
        max_length=15,
        null=True,
        blank=True,
        validators=[phone_regex],
        db_index=True,
        help_text='Optional phone number (can be verified later)'
    )

    full_name = models.CharField(
        max_length=255,
        blank=False,
        help_text='User full name'
    )

    # ========================================================================
    # Role & Status Fields
    # ========================================================================

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='BUYER',
        db_index=True,
        help_text='User role in the platform'
    )

    is_active = models.BooleanField(
        default=True,
        help_text='Designates whether this user account should be treated as active'
    )

    is_staff = models.BooleanField(
        default=False,
        help_text='Designates whether the user can log into this admin site'
    )

    # ========================================================================
    # Timestamp Fields
    # ========================================================================

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Account creation timestamp'
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        help_text='Last update timestamp'
    )

    last_login = models.DateTimeField(
        null=True,
        blank=True,
        help_text='Last login timestamp'
    )

    # ========================================================================
    # Additional Fields
    # ========================================================================

    profile_image = models.ImageField(
        upload_to='profiles/',
        null=True,
        blank=True,
        help_text='User profile picture'
    )

    is_phone_verified = models.BooleanField(
        default=False,
        help_text='Whether phone number is OTP verified'
    )

    is_email_verified = models.BooleanField(
        default=False,
        help_text='Whether email is verified'
    )

    # ========================================================================
    # Configuration
    # ========================================================================

    objects = CustomUserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['full_name']
    EMAIL_FIELD = 'email'

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['phone_number']),
            models.Index(fields=['role']),
            models.Index(fields=['is_active']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.full_name} ({self.email})"

    def get_full_name(self):
        """Return the user's full name."""
        return self.full_name.strip()

    def get_short_name(self):
        """Return the user's short name (first name)."""
        return self.full_name.split()[0] if self.full_name else ""

    @property
    def is_buyer(self):
        """Check if user is a buyer."""
        return self.role == 'BUYER'

    @property
    def is_shopkeeper(self):
        """Check if user is a shopkeeper."""
        return self.role == 'SHOPKEEPER'

    @property
    def is_delivery_boy(self):
        """Check if user is a delivery boy."""
        return self.role == 'DELIVERY_BOY'

    @property
    def is_admin_user(self):
        """Check if user is an administrator."""
        return self.role == 'ADMIN'

    @property
    def is_guest_user(self):
        """Check if user is a guest."""
        return self.role == 'GUEST'

    def update_last_login(self):
        """Update the last login timestamp."""
        self.last_login = timezone.now()
        self.save(update_fields=['last_login'])

    def mark_phone_verified(self):
        """Mark phone number as verified."""
        self.is_phone_verified = True
        self.save(update_fields=['is_phone_verified'])

    def mark_email_verified(self):
        """Mark email as verified."""
        self.is_email_verified = True
        self.save(update_fields=['is_email_verified'])


# ============================================================================
# SHOP PROFILE MODEL
# ============================================================================

class ShopProfile(models.Model):
    """
    Profile model for Shopkeeper role users.
    Stores shop-specific information and location data.
    """

    SHOP_TYPE_CHOICES = [
        ('GROCERY', 'Grocery Store'),
        ('PHARMACY', 'Pharmacy'),
        ('EDUCATION', 'Education/Books'),
        ('ELECTRONICS', 'Electronics'),
        ('CLOTHING', 'Clothing/Fashion'),
        ('RESTAURANT', 'Restaurant/Food'),
        ('DAIRY', 'Dairy/Milk'),
        ('AGRICULTURE', 'Agriculture/Seeds'),
        ('HARDWARE', 'Hardware/Tools'),
        ('BEAUTY', 'Beauty/Cosmetics'),
        ('MOBILE', 'Mobile Shop'),
        ('FURNITURE', 'Furniture'),
        ('SPORTS', 'Sports/Gym Equipment'),
        ('TOYS', 'Toys/Games'),
        ('GIFTS', 'Gifts/Crafts'),
        ('STATIONERY', 'Stationery/Office'),
        ('BAKERY', 'Bakery'),
        ('MEAT', 'Meat/Butcher'),
        ('FISH', 'Fish/Seafood'),
        ('VEGETABLES', 'Vegetables/Fruits'),
        ('OTHER', 'Other'),
    ]

    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='shop_profile',
        limit_choices_to={'role': 'SHOPKEEPER'},
        help_text='Reference to CustomUser with SHOPKEEPER role'
    )

    shop_name = models.CharField(
        max_length=255,
        help_text='Name of the shop'
    )

    shop_type = models.CharField(
        max_length=50,
        choices=SHOP_TYPE_CHOICES,
        default='OTHER',
        db_index=True,
        help_text='Type/category of shop'
    )

    description = models.TextField(
        blank=True,
        help_text='Shop description/about'
    )

    address = models.TextField(
        help_text='Complete shop address'
    )

    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        help_text='Shop latitude coordinate'
    )

    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        help_text='Shop longitude coordinate'
    )

    is_verified = models.BooleanField(
        default=False,
        db_index=True,
        help_text='Admin verification status'
    )

    is_active = models.BooleanField(
        default=True,
        help_text='Shop operational status'
    )

    rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0.00,
        help_text='Average shop rating (0.00 to 5.00)'
    )

    total_reviews = models.IntegerField(
        default=0,
        help_text='Total number of reviews'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Shop profile creation timestamp'
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        help_text='Last update timestamp'
    )

    class Meta:
        verbose_name = 'Shop Profile'
        verbose_name_plural = 'Shop Profiles'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['shop_type']),
            models.Index(fields=['is_verified']),
            models.Index(fields=['is_active']),
            models.Index(fields=['latitude', 'longitude']),
        ]

    def __str__(self):
        return f"{self.shop_name} ({self.get_shop_type_display()})"

    def get_distance_from_point(self, lat, lng):
        """
        Calculate approximate distance from given coordinates (in km).
        Uses simplified Haversine formula.
        """
        from decimal import Decimal
        import math
        
        lat1 = float(self.latitude)
        lon1 = float(self.longitude)
        lat2 = float(lat)
        lon2 = float(lng)
        
        R = 6371  # Earth's radius in km
        
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        
        a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * \
            math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
        
        c = 2 * math.asin(math.sqrt(a))
        distance = R * c
        
        return round(distance, 2)


# ============================================================================
# DELIVERY PROFILE MODEL
# ============================================================================

class DeliveryProfile(models.Model):
    """
    Profile model for Delivery Boy role users.
    Tracks delivery staff location and availability status.
    """

    VEHICLE_TYPE_CHOICES = [
        ('BICYCLE', 'Bicycle'),
        ('MOTORCYCLE', 'Motorcycle/Scooter'),
        ('AUTO', 'Auto-Rickshaw'),
        ('CAR', 'Car'),
        ('VAN', 'Van'),
        ('WALKING', 'Walking/Foot'),
    ]

    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='delivery_profile',
        limit_choices_to={'role': 'DELIVERY_BOY'},
        help_text='Reference to CustomUser with DELIVERY_BOY role'
    )

    vehicle_type = models.CharField(
        max_length=50,
        choices=VEHICLE_TYPE_CHOICES,
        default='MOTORCYCLE',
        help_text='Type of delivery vehicle'
    )

    vehicle_number = models.CharField(
        max_length=20,
        blank=True,
        help_text='Vehicle registration number/plate'
    )

    current_latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        help_text='Current location latitude'
    )

    current_longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        help_text='Current location longitude'
    )

    is_available = models.BooleanField(
        default=False,
        db_index=True,
        help_text='Whether delivery boy is available for orders'
    )

    total_deliveries = models.IntegerField(
        default=0,
        help_text='Total number of completed deliveries'
    )

    rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0.00,
        help_text='Average delivery rating (0.00 to 5.00)'
    )

    total_reviews = models.IntegerField(
        default=0,
        help_text='Total number of reviews'
    )

    total_earnings = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        help_text='Total earnings from deliveries'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Profile creation timestamp'
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        help_text='Last update timestamp'
    )

    class Meta:
        verbose_name = 'Delivery Profile'
        verbose_name_plural = 'Delivery Profiles'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['is_available']),
            models.Index(fields=['current_latitude', 'current_longitude']),
        ]

    def __str__(self):
        return f"{self.user.full_name} - {self.get_vehicle_type_display()}"

    def update_location(self, latitude, longitude):
        """Update delivery boy's current location."""
        self.current_latitude = latitude
        self.current_longitude = longitude
        self.save(update_fields=['current_latitude', 'current_longitude'])

    def set_available(self):
        """Mark delivery boy as available."""
        self.is_available = True
        self.save(update_fields=['is_available'])

    def set_unavailable(self):
        """Mark delivery boy as unavailable."""
        self.is_available = False
        self.save(update_fields=['is_available'])


# ============================================================================
# USER WALLET MODEL
# ============================================================================

class UserWallet(models.Model):
    """
    Wallet model for all users (BUYER, SHOPKEEPER, DELIVERY_BOY, ADMIN).
    Tracks user balance for transactions, refunds, and earnings.
    """

    WALLET_TYPE_CHOICES = [
        ('BUYER', 'Buyer Wallet'),
        ('SHOPKEEPER', 'Shop Earnings'),
        ('DELIVERY_BOY', 'Delivery Earnings'),
        ('ADMIN', 'Admin Account'),
    ]

    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='wallet',
        help_text='Reference to CustomUser'
    )

    withdrawable_balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00,
        help_text='Current withdrawable wallet balance'
    )

    pending_balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00,
        help_text='Pending balance awaiting escrow clearance'
    )

    is_active = models.BooleanField(
        default=True,
        help_text='Wallet active status'
    )

    total_credited = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00,
        help_text='Total amount credited to wallet'
    )

    total_debited = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00,
        help_text='Total amount debited from wallet'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Wallet creation timestamp'
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        help_text='Last update timestamp'
    )

    class Meta:
        verbose_name = 'User Wallet'
        verbose_name_plural = 'User Wallets'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return f"{self.user.full_name} - Wallet (₹{self.withdrawable_balance})"

    def add_balance(self, amount, description=''):
        """
        Add amount to wallet balance.
        
        Args:
            amount: Decimal amount to add
            description: Transaction description
        """
        self.withdrawable_balance += amount
        self.total_credited += amount
        self.save(update_fields=['withdrawable_balance', 'total_credited'])
        return True

    def deduct_balance(self, amount, description=''):
        """
        Deduct amount from wallet balance.
        
        Args:
            amount: Decimal amount to deduct
            description: Transaction description
        
        Returns:
            bool: True if successful, False if insufficient balance
        """
        if self.withdrawable_balance >= amount:
            self.withdrawable_balance -= amount
            self.total_debited += amount
            self.save(update_fields=['withdrawable_balance', 'total_debited'])
            return True
        return False

    def get_balance(self):
        """Get current wallet balance."""
        return self.withdrawable_balance

    def activate(self):
        """Activate wallet."""
        self.is_active = True
        self.save(update_fields=['is_active'])

    def deactivate(self):
        """Deactivate wallet."""
        self.is_active = False
        self.save(update_fields=['is_active'])


# ============================================================================
# WALLET TRANSACTION MODEL
# ============================================================================

class WalletTransaction(models.Model):
    """
    Passbook entry for wallet transactions.
    """
    TRANSACTION_TYPE_CHOICES = [
        ('CREDIT', 'Credit'),
        ('DEBIT', 'Debit'),
    ]
    
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
    ]

    wallet = models.ForeignKey(
        UserWallet,
        on_delete=models.CASCADE,
        related_name='transactions'
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPE_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='COMPLETED')
    description = models.CharField(max_length=255)
    reference_order = models.ForeignKey(
        'Order', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='wallet_transactions'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.transaction_type} of ₹{self.amount} for {self.wallet.user.full_name}"


# ============================================================================
# CATEGORY MODEL
# ============================================================================

class Category(models.Model):
    """
    Product category model for organizing products.
    Categories can be shared across shops (e.g., GROCERY, PHARMACY, etc.).
    """

    CATEGORY_CHOICES = [
        ('GROCERY', 'Grocery & Daily Essentials'),
        ('PHARMACY', 'Pharmacy & Medicine'),
        ('ELECTRONICS', 'Electronics & Gadgets'),
        ('CLOTHING', 'Clothing & Fashion'),
        ('BOOKS', 'Books & Stationery'),
        ('BEAUTY', 'Beauty & Personal Care'),
        ('FURNITURE', 'Furniture & Home Decor'),
        ('SPORTS', 'Sports & Fitness'),
        ('TOYS', 'Toys & Games'),
        ('FOOD', 'Food & Beverages'),
        ('AGRICULTURE', 'Agriculture & Seeds'),
        ('HARDWARE', 'Hardware & Tools'),
        ('AUTOMOTIVE', 'Automotive & Accessories'),
        ('PETS', 'Pets & Pet Care'),
        ('OTHER', 'Other'),
    ]

    name = models.CharField(
        max_length=100,
        unique=True,
        db_index=True,
        help_text='Category name'
    )

    slug = models.SlugField(
        unique=True,
        help_text='URL-friendly category slug'
    )

    description = models.TextField(
        blank=True,
        help_text='Category description'
    )

    icon = models.ImageField(
        upload_to='categories/',
        null=True,
        blank=True,
        help_text='Category icon/image'
    )

    is_active = models.BooleanField(
        default=True,
        help_text='Category active status'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Creation timestamp'
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        help_text='Last update timestamp'
    )

    class Meta:
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'
        ordering = ['name']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        """Auto-generate slug from name."""
        if not self.slug:
            from django.utils.text import slugify
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


# ============================================================================
# PRODUCT MODEL
# ============================================================================

class Product(models.Model):
    """
    Product model for shopkeeper inventory.
    Products belong to a specific shop and category.
    Supports pricing, discounts, and stock management.
    """

    shop = models.ForeignKey(
        ShopProfile,
        on_delete=models.CASCADE,
        related_name='products',
        help_text='Reference to the shop selling this product'
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=False,
        related_name='products',
        help_text='Product category'
    )

    name = models.CharField(
        max_length=255,
        help_text='Product name'
    )

    description = models.TextField(
        blank=True,
        help_text='Detailed product description'
    )

    base_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text='Original/base price of product'
    )

    discount_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='Discounted price (if applicable)'
    )

    stock_quantity = models.IntegerField(
        default=0,
        help_text='Available stock quantity'
    )

    unit = models.CharField(
        max_length=50,
        default='piece',
        help_text='Unit of measurement (piece, kg, liter, etc.)'
    )

    image = models.ImageField(
        upload_to='products/',
        help_text='Product image'
    )

    is_active = models.BooleanField(
        default=True,
        db_index=True,
        help_text='Product active status'
    )

    rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0.00,
        help_text='Average product rating (0-5)'
    )

    total_reviews = models.IntegerField(
        default=0,
        help_text='Total number of reviews'
    )

    total_sold = models.IntegerField(
        default=0,
        help_text='Total units sold'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Product creation timestamp'
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        help_text='Last update timestamp'
    )

    class Meta:
        verbose_name = 'Product'
        verbose_name_plural = 'Products'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['shop']),
            models.Index(fields=['category']),
            models.Index(fields=['is_active']),
            models.Index(fields=['name']),
            models.Index(fields=['shop', 'is_active']),
        ]
        unique_together = [['shop', 'name']]  # Same product name not allowed in same shop

    def __str__(self):
        return f"{self.name} - {self.shop.shop_name}"

    def get_current_price(self):
        """Get current price (discount_price if available, else base_price)."""
        return self.discount_price if self.discount_price else self.base_price

    def get_discount_percentage(self):
        """Calculate discount percentage."""
        if self.discount_price and self.discount_price < self.base_price:
            discount = ((self.base_price - self.discount_price) / self.base_price) * 100
            return round(discount, 2)
        return 0.0

    def is_in_stock(self):
        """Check if product is in stock."""
        return self.stock_quantity > 0

    def reduce_stock(self, quantity):
        """
        Reduce stock after purchase.
        
        Args:
            quantity: Quantity to reduce
        
        Returns:
            bool: True if successful, False if insufficient stock
        """
        if self.stock_quantity >= quantity:
            self.stock_quantity -= quantity
            self.total_sold += quantity
            self.save(update_fields=['stock_quantity', 'total_sold'])
            return True
        return False

    def add_stock(self, quantity):
        """
        Add stock to inventory.
        
        Args:
            quantity: Quantity to add
        """
        self.stock_quantity += quantity
        self.save(update_fields=['stock_quantity'])

    def update_rating(self, new_rating):
        """
        Update product rating (typically from review system).
        
        Args:
            new_rating: New average rating
        """
        self.rating = new_rating
        self.save(update_fields=['rating'])


# ============================================================================
# CART MODELS
# ============================================================================

class Cart(models.Model):
    """
    Shopping cart linked to a user. A user has only one active cart.
    """
    user = models.OneToOneField(
        CustomUser, 
        on_delete=models.CASCADE, 
        related_name='cart'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Cart - {self.user.full_name}"


class CartItem(models.Model):
    """
    Items placed inside a specific shopping cart.
    """
    cart = models.ForeignKey(
        Cart, 
        on_delete=models.CASCADE, 
        related_name='items'
    )
    product = models.ForeignKey(
        Product, 
        on_delete=models.CASCADE
    )
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [['cart', 'product']]
        ordering = ['added_at']

    def __str__(self):
        return f"{self.quantity} x {self.product.name} (Cart: {self.cart.user.full_name})"


# ============================================================================
# COUPON MODEL
# ============================================================================

class Coupon(models.Model):
    """
    Coupon model for checkout discounts.
    """
    DISCOUNT_TYPE_CHOICES = [
        ('PERCENTAGE', 'Percentage'),
        ('FIXED', 'Fixed Amount'),
    ]

    code = models.CharField(max_length=20, unique=True)
    discount_type = models.CharField(max_length=10, choices=DISCOUNT_TYPE_CHOICES)
    discount_value = models.DecimalField(max_digits=10, decimal_places=2)
    min_order_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    max_discount_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    valid_from = models.DateTimeField()
    valid_to = models.DateTimeField()
    active = models.BooleanField(default=True)
    usage_limit = models.IntegerField(default=100)
    times_used = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.code


# ============================================================================
# ORDER MODELS
# ============================================================================

class Order(models.Model):
    """
    Order record created upon successful checkout.
    """
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('CONFIRMED', 'Confirmed'),
        ('OUT_FOR_DELIVERY', 'Out for Delivery'),
        ('DELIVERED', 'Delivered'),
        ('CANCELLED', 'Cancelled'),
    ]
    
    PAYMENT_METHOD_CHOICES = [
        ('COD', 'Cash on Delivery'),
        ('UPI', 'UPI Payment'),
        ('UDHAAR', 'Udhaar / Store Credit'),
        ('EMI', 'EMI (Installments)'),
    ]

    PAYMENT_STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('VERIFIED', 'Verified'),
        ('FAILED', 'Failed'),
    ]

    user = models.ForeignKey(
        CustomUser, 
        on_delete=models.CASCADE, 
        related_name='orders'
    )
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, default='COD')
    transaction_id = models.CharField(max_length=100, null=True, blank=True, help_text='UPI Transaction ID/UTR')
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='PENDING')
    delivery_boy = models.ForeignKey(
        DeliveryProfile, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='deliveries'
    )
    coupon = models.ForeignKey(
        Coupon,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='orders'
    )
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Order #{self.id} - {self.user.full_name} ({self.status})"


class OrderItem(models.Model):
    """
    A snapshot of the product and its price at the time of purchase.
    """
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    quantity = models.PositiveIntegerField(default=1)
    # Snapshot of the price at the time of order creation
    price = models.DecimalField(max_digits=10, decimal_places=2) 

    def __str__(self):
        return f"{self.quantity} x {self.product.name if self.product else 'Deleted Product'}"


# ============================================================================
# CREDIT ACCOUNT MODELS (DIGITAL KHATA)
# ============================================================================

class CreditAccount(models.Model):
    """
    Digital Khata / Udhaar account tracking credit between a buyer and a shop.
    """
    buyer = models.ForeignKey(
        CustomUser, 
        on_delete=models.CASCADE, 
        related_name='credit_accounts',
        help_text='Buyer who owes money'
    )
    shop = models.ForeignKey(
        ShopProfile, 
        on_delete=models.CASCADE, 
        related_name='shop_credits',
        help_text='Shop that extended the credit'
    )
    credit_limit = models.DecimalField(max_digits=10, decimal_places=2, default=20000.00)
    current_balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [['buyer', 'shop']]
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.buyer.full_name} owes ₹{self.current_balance} to {self.shop.shop_name}"


# ============================================================================
# KYC DOCUMENT MODEL
# ============================================================================

class KYCDocument(models.Model):
    """
    KYC Document model for identity and bank verification.
    Required for withdrawing funds from UserWallet.
    """
    VERIFICATION_STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]

    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='kyc_document',
        help_text='User submitting KYC'
    )
    aadhaar_number = models.CharField(max_length=20, help_text='Aadhaar Card Number')
    pan_number = models.CharField(max_length=20, help_text='PAN Card Number')
    bank_account_number = models.CharField(max_length=50, help_text='Bank Account Number')
    ifsc_code = models.CharField(max_length=20, help_text='Bank IFSC Code')
    upi_id = models.CharField(max_length=100, null=True, blank=True, help_text='UPI ID for payments')
    verification_status = models.CharField(max_length=20, choices=VERIFICATION_STATUS_CHOICES, default='PENDING')
    admin_remarks = models.TextField(blank=True, help_text='Remarks from admin regarding approval/rejection')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"KYC - {self.user.full_name} ({self.verification_status})"


# ============================================================================
# NOTIFICATION MODEL
# ============================================================================

class Notification(models.Model):
    """
    In-app notification model for users.
    """
    NOTIFICATION_TYPE_CHOICES = [
        ('ORDER', 'Order Update'),
        ('WALLET', 'Wallet Update'),
        ('DELIVERY', 'Delivery Update'),
        ('ALERT', 'System Alert'),
        ('BROADCAST', 'Admin Broadcast'),
    ]

    PRIORITY_CHOICES = [
        ('NORMAL', 'Normal'),
        ('HIGH', 'High'),
        ('URGENT', 'Urgent'),
    ]

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=255)
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPE_CHOICES, default='ALERT')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='NORMAL')
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [models.Index(fields=['user', 'is_read'])]

    def __str__(self):
        return f"{self.notification_type} for {self.user.full_name} - {self.title}"


# ============================================================================
# SUPPORT TICKET MODELS
# ============================================================================

class SupportTicket(models.Model):
    """
    Model for customer support tickets.
    """
    STATUS_CHOICES = [
        ('OPEN', 'Open'),
        ('IN_PROGRESS', 'In Progress'),
        ('CLOSED', 'Closed'),
    ]

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='tickets')
    subject = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='OPEN')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return f"Ticket #{self.id} - {self.subject} ({self.status})"


class ChatMessage(models.Model):
    """
    Model for chat messages within a support ticket.
    """
    ticket = models.ForeignKey(SupportTicket, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"Message by {self.sender.full_name} on Ticket #{self.ticket.id}"


# ============================================================================
# SEARCH & RECOMMENDATIONS MODELS
# ============================================================================

class ProductViewHistory(models.Model):
    """
    Model to track user product view history for recommendations.
    """
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='view_history')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='views')
    viewed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-viewed_at']

    def __str__(self):
        return f"{self.user.full_name} viewed {self.product.name}"


# ============================================================================
# EMI SYSTEM MODELS
# ============================================================================

class EMIPlan(models.Model):
    """
    Tracks the EMI plan mapped to an order.
    """
    STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('COMPLETED', 'Completed'),
        ('DEFAULTED', 'Defaulted'),
    ]
    
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='emi_plan')
    buyer = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='emi_plans')
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    emi_months = models.IntegerField()
    monthly_installment = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ACTIVE')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"EMI Plan #{self.id} for Order #{self.order.id}"


class EMIInstallment(models.Model):
    """
    Tracks individual monthly installments within an EMI plan.
    """
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('PAID', 'Paid'),
        ('OVERDUE', 'Overdue'),
    ]
    
    emi_plan = models.ForeignKey(EMIPlan, on_delete=models.CASCADE, related_name='installments')
    installment_number = models.IntegerField()
    due_date = models.DateField()
    amount_due = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    paid_on = models.DateTimeField(null=True, blank=True)


# ============================================================================
# IOT & WEATHER MODELS
# ============================================================================

class IoTNode(models.Model):
    """
    Model representing a physical IoT sensor device.
    """
    device_id = models.CharField(max_length=100, unique=True)
    location_name = models.CharField(max_length=255)
    latitude = models.FloatField()
    longitude = models.FloatField()
    is_active = models.BooleanField(default=True)
    last_active = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.location_name} ({self.device_id})"


class WeatherData(models.Model):
    """
    Model for storing weather and soil data from IoT nodes.
    """
    node = models.ForeignKey(IoTNode, on_delete=models.CASCADE, related_name='weather_data')
    temperature = models.FloatField()
    humidity = models.FloatField()
    soil_moisture = models.FloatField(null=True, blank=True)
    rainfall = models.FloatField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"Weather at {self.node.location_name} on {self.timestamp}"


class FarmerReport(models.Model):
    """
    Model for farmers to submit manual field reports.
    """
    farmer = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='farm_reports')
    crop_name = models.CharField(max_length=100)
    issue_description = models.TextField()
    image = models.ImageField(upload_to='farm_reports/', null=True, blank=True)
    reported_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-reported_at']

    def __str__(self):
        return f"Report by {self.farmer.full_name} for {self.crop_name}"


# ============================================================================
# VIDEO & MEDIA MODELS
# ============================================================================

class VideoCategory(models.Model):
    """
    Category for organizing educational/informational videos.
    """
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Video(models.Model):
    """
    Model for educational YouTube videos.
    """
    AUDIENCE_CHOICES = [
        ('FARMERS', 'Farmers'),
        ('SHOPKEEPERS', 'Shopkeepers'),
        ('DELIVERY_BOYS', 'Delivery Boys'),
        ('ALL', 'All Users'),
    ]

    category = models.ForeignKey(VideoCategory, on_delete=models.CASCADE, related_name='videos')
    title = models.CharField(max_length=255)
    youtube_url = models.URLField()
    youtube_video_id = models.CharField(max_length=20)
    local_video_file = models.FileField(upload_to='videos/local/', null=True, blank=True, help_text="Self-hosted educational video file (TOS compliant)")
    description = models.TextField(blank=True)
    target_audience = models.CharField(max_length=20, choices=AUDIENCE_CHOICES, default='ALL')
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


# ============================================================================
# GIS MAP SYSTEM MODELS
# ============================================================================

class MapConfiguration(models.Model):
    """
    Singleton model to store map configuration and fallback settings.
    """
    use_custom_drone_map = models.BooleanField(default=True)
    fallback_to_osm = models.BooleanField(default=True)
    osm_tile_url = models.CharField(max_length=255, default='https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png')

    def save(self, *args, **kwargs):
        self.pk = 1  # Enforce Singleton pattern
        super(MapConfiguration, self).save(*args, **kwargs)

    def __str__(self):
        return "Map Configuration"


class MapLandmark(models.Model):
    """
    Local landmarks to assist with drone map context and routing.
    """
    LANDMARK_CHOICES = [
        ('SCHOOL', 'School'),
        ('HOSPITAL', 'Hospital'),
        ('MARKET', 'Market'),
        ('MASJID', 'Masjid'),
        ('OTHER', 'Other'),
    ]
    SOURCE_CHOICES = [
        ('CUSTOM', 'Custom Drone Map'),
        ('OSM', 'OpenStreetMap'),
    ]
    
    name = models.CharField(max_length=255)
    landmark_type = models.CharField(max_length=20, choices=LANDMARK_CHOICES, default='OTHER')
    latitude = models.FloatField()
    longitude = models.FloatField()
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default='CUSTOM')

    def __str__(self):
        return self.name


class MapZone(models.Model):
    """
    Polygonal areas defining distinct zones (e.g., restricted delivery areas or weather zones).
    """
    ZONE_CHOICES = [
        ('DELIVERY', 'Delivery Zone'),
        ('WEATHER', 'Weather Zone'),
    ]
    
    name = models.CharField(max_length=255)
    zone_type = models.CharField(max_length=20, choices=ZONE_CHOICES, default='DELIVERY')
    polygon_coordinates = models.JSONField(help_text="Array of lat/lng objects defining the polygon")

    def __str__(self):
        return self.name


class DeliveryTracking(models.Model):
    """
    Live GPS tracking data for active deliveries.
    """
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='tracking')
    delivery_boy = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='delivery_trackings')
    current_latitude = models.FloatField()
    current_longitude = models.FloatField()
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Tracking for Order #{self.order.id}"


# ============================================================================
# ADMIN REGISTRATION MODELS
# ============================================================================

class AdminApplication(models.Model):
    """
    Model for regular users applying to become Admins.
    """
    STATUS_CHOICES = [
        ('APPLIED', 'Applied'),
        ('TEST_PASSED', 'Test Passed'),
        ('INTERVIEW_SCHEDULED', 'Interview Scheduled'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]

    applicant = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='admin_applications')
    test_score = models.IntegerField(null=True, blank=True)
    interview_date = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='APPLIED')
    admin_remarks = models.TextField(blank=True)
    applied_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-applied_on']

    def __str__(self):
        return f"Application by {self.applicant.full_name} ({self.status})"
