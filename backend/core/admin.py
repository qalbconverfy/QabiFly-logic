from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from .models import CustomUser, ShopProfile, DeliveryProfile, UserWallet, Category, Product


@admin.register(CustomUser)
class CustomUserAdmin(BaseUserAdmin):
    """
    Custom admin interface for CustomUser model.
    Uses phone_number as the unique identifier instead of username.
    """

    # ========================================================================
    # List Display Configuration
    # ========================================================================

    list_display = (
        'phone_number',
        'full_name',
        'role',
        'is_phone_verified',
        'is_active',
        'is_staff',
        'created_at',
    )

    list_filter = (
        'role',
        'is_active',
        'is_staff',
        'is_phone_verified',
        'is_email_verified',
        'created_at',
    )

    search_fields = (
        'phone_number',
        'full_name',
        'email',
    )

    ordering = ('-created_at',)

    date_hierarchy = 'created_at'

    # ========================================================================
    # Form Display Configuration
    # ========================================================================

    fieldsets = (
        (_('Authentication'), {
            'fields': ('phone_number', 'password'),
        }),
        (_('Personal Information'), {
            'fields': (
                'full_name',
                'email',
                'profile_image',
            ),
        }),
        (_('Role & Status'), {
            'fields': (
                'role',
                'is_active',
                'is_staff',
                'is_superuser',
            ),
        }),
        (_('Verification Status'), {
            'fields': (
                'is_phone_verified',
                'is_email_verified',
            ),
        }),
        (_('Permissions'), {
            'fields': ('groups', 'user_permissions'),
            'classes': ('collapse',),
        }),
        (_('Important Dates'), {
            'fields': (
                'last_login',
                'created_at',
                'updated_at',
            ),
            'classes': ('collapse',),
        }),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'phone_number',
                'full_name',
                'email',
                'role',
                'password1',
                'password2',
            ),
        }),
    )

    # ========================================================================
    # Read-only Fields
    # ========================================================================

    readonly_fields = (
        'created_at',
        'updated_at',
        'last_login',
    )

    # ========================================================================
    # Filter Horizontal (Many-to-many fields)
    # ========================================================================

    filter_horizontal = (
        'groups',
        'user_permissions',
    )

    # ========================================================================
    # Actions
    # ========================================================================

    actions = [
        'mark_active',
        'mark_inactive',
        'mark_phone_verified',
        'mark_email_verified',
        'convert_to_buyer',
        'convert_to_shopkeeper',
        'convert_to_delivery_boy',
    ]

    @admin.action(
        description=_('Mark selected users as active'),
        permissions=['change']
    )
    def mark_active(self, request, queryset):
        """Mark users as active."""
        updated = queryset.update(is_active=True)
        self.message_user(request, _(f'{updated} user(s) marked as active.'))

    @admin.action(
        description=_('Mark selected users as inactive'),
        permissions=['change']
    )
    def mark_inactive(self, request, queryset):
        """Mark users as inactive."""
        updated = queryset.update(is_active=False)
        self.message_user(request, _(f'{updated} user(s) marked as inactive.'))

    @admin.action(
        description=_('Mark phone as verified for selected users'),
        permissions=['change']
    )
    def mark_phone_verified(self, request, queryset):
        """Mark phone numbers as verified."""
        updated = queryset.update(is_phone_verified=True)
        self.message_user(request, _(f'{updated} user(s) phone number(s) marked as verified.'))

    @admin.action(
        description=_('Mark email as verified for selected users'),
        permissions=['change']
    )
    def mark_email_verified(self, request, queryset):
        """Mark emails as verified."""
        updated = queryset.update(is_email_verified=True)
        self.message_user(request, _(f'{updated} user(s) email(s) marked as verified.'))

    @admin.action(
        description=_('Convert selected users to Buyer role'),
        permissions=['change']
    )
    def convert_to_buyer(self, request, queryset):
        """Convert users to Buyer role."""
        updated = queryset.update(role='BUYER')
        self.message_user(request, _(f'{updated} user(s) converted to Buyer.'))

    @admin.action(
        description=_('Convert selected users to Shopkeeper role'),
        permissions=['change']
    )
    def convert_to_shopkeeper(self, request, queryset):
        """Convert users to Shopkeeper role."""
        updated = queryset.update(role='SHOPKEEPER')
        self.message_user(request, _(f'{updated} user(s) converted to Shopkeeper.'))

    @admin.action(
        description=_('Convert selected users to Delivery Boy role'),
        permissions=['change']
    )
    def convert_to_delivery_boy(self, request, queryset):
        """Convert users to Delivery Boy role."""
        updated = queryset.update(role='DELIVERY_BOY')
        self.message_user(request, _(f'{updated} user(s) converted to Delivery Boy.'))

    # ========================================================================
    # Custom Methods
    # ========================================================================

    def get_readonly_fields(self, request, obj=None):
        """
        Prevent editing phone_number for existing users.
        """
        if obj:
            return self.readonly_fields + ('phone_number',)
        return self.readonly_fields


# ============================================================================
# SHOP PROFILE ADMIN
# ============================================================================

@admin.register(ShopProfile)
class ShopProfileAdmin(admin.ModelAdmin):
    """
    Admin interface for ShopProfile model.
    Manage shopkeeper profiles and verify shops.
    """

    list_display = (
        'shop_name',
        'user_phone',
        'shop_type',
        'is_verified',
        'is_active',
        'rating',
        'created_at',
    )

    list_filter = (
        'shop_type',
        'is_verified',
        'is_active',
        'rating',
        'created_at',
    )

    search_fields = (
        'shop_name',
        'user__phone_number',
        'user__full_name',
        'address',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
        'rating',
        'total_reviews',
        'latitude',
        'longitude',
    )

    fieldsets = (
        (_('Shop Owner'), {
            'fields': ('user',),
        }),
        (_('Shop Information'), {
            'fields': (
                'shop_name',
                'shop_type',
                'description',
            ),
        }),
        (_('Location'), {
            'fields': (
                'address',
                'latitude',
                'longitude',
            ),
        }),
        (_('Verification & Status'), {
            'fields': (
                'is_verified',
                'is_active',
            ),
        }),
        (_('Performance'), {
            'fields': (
                'rating',
                'total_reviews',
            ),
        }),
        (_('Timestamps'), {
            'fields': (
                'created_at',
                'updated_at',
            ),
            'classes': ('collapse',),
        }),
    )

    date_hierarchy = 'created_at'
    ordering = ('-created_at',)

    actions = [
        'verify_shops',
        'unverify_shops',
        'activate_shops',
        'deactivate_shops',
    ]

    @admin.action(description=_('Mark selected shops as verified'))
    def verify_shops(self, request, queryset):
        """Verify selected shops."""
        updated = queryset.update(is_verified=True)
        self.message_user(request, _(f'{updated} shop(s) verified.'))

    @admin.action(description=_('Mark selected shops as unverified'))
    def unverify_shops(self, request, queryset):
        """Unverify selected shops."""
        updated = queryset.update(is_verified=False)
        self.message_user(request, _(f'{updated} shop(s) unverified.'))

    @admin.action(description=_('Activate selected shops'))
    def activate_shops(self, request, queryset):
        """Activate selected shops."""
        updated = queryset.update(is_active=True)
        self.message_user(request, _(f'{updated} shop(s) activated.'))

    @admin.action(description=_('Deactivate selected shops'))
    def deactivate_shops(self, request, queryset):
        """Deactivate selected shops."""
        updated = queryset.update(is_active=False)
        self.message_user(request, _(f'{updated} shop(s) deactivated.'))

    def user_phone(self, obj):
        """Display user phone number."""
        return obj.user.phone_number

    user_phone.short_description = 'Owner Phone'


# ============================================================================
# DELIVERY PROFILE ADMIN
# ============================================================================

@admin.register(DeliveryProfile)
class DeliveryProfileAdmin(admin.ModelAdmin):
    """
    Admin interface for DeliveryProfile model.
    Manage delivery boy profiles and availability.
    """

    list_display = (
        'user_name',
        'user_phone',
        'vehicle_type',
        'is_available',
        'total_deliveries',
        'rating',
        'total_earnings',
        'created_at',
    )

    list_filter = (
        'vehicle_type',
        'is_available',
        'rating',
        'created_at',
    )

    search_fields = (
        'user__phone_number',
        'user__full_name',
        'vehicle_number',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
        'current_latitude',
        'current_longitude',
        'total_deliveries',
        'rating',
        'total_reviews',
        'total_earnings',
    )

    fieldsets = (
        (_('Delivery Boy'), {
            'fields': ('user',),
        }),
        (_('Vehicle Information'), {
            'fields': (
                'vehicle_type',
                'vehicle_number',
            ),
        }),
        (_('Current Location'), {
            'fields': (
                'current_latitude',
                'current_longitude',
            ),
        }),
        (_('Status'), {
            'fields': ('is_available',),
        }),
        (_('Performance'), {
            'fields': (
                'total_deliveries',
                'rating',
                'total_reviews',
            ),
        }),
        (_('Earnings'), {
            'fields': ('total_earnings',),
        }),
        (_('Timestamps'), {
            'fields': (
                'created_at',
                'updated_at',
            ),
            'classes': ('collapse',),
        }),
    )

    date_hierarchy = 'created_at'
    ordering = ('-created_at',)

    actions = [
        'mark_available',
        'mark_unavailable',
    ]

    @admin.action(description=_('Mark selected as available'))
    def mark_available(self, request, queryset):
        """Mark delivery boys as available."""
        updated = queryset.update(is_available=True)
        self.message_user(request, _(f'{updated} delivery boy(s) marked as available.'))

    @admin.action(description=_('Mark selected as unavailable'))
    def mark_unavailable(self, request, queryset):
        """Mark delivery boys as unavailable."""
        updated = queryset.update(is_available=False)
        self.message_user(request, _(f'{updated} delivery boy(s) marked as unavailable.'))

    def user_name(self, obj):
        """Display user name."""
        return obj.user.full_name

    user_name.short_description = 'Name'

    def user_phone(self, obj):
        """Display user phone number."""
        return obj.user.phone_number

    user_phone.short_description = 'Phone'


# ============================================================================
# USER WALLET ADMIN
# ============================================================================

@admin.register(UserWallet)
class UserWalletAdmin(admin.ModelAdmin):
    """
    Admin interface for UserWallet model.
    Monitor user balances and transactions.
    """

    list_display = (
        'user_phone',
        'user_name',
        'withdrawable_balance_display',
        'is_active',
        'total_credited',
        'total_debited',
        'created_at',
    )

    list_filter = (
        'is_active',
        'created_at',
    )

    search_fields = (
        'user__phone_number',
        'user__full_name',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
        'total_credited',
        'total_debited',
    )

    fieldsets = (
        (_('User'), {
            'fields': ('user',),
        }),
        (_('Balance'), {
            'fields': ('withdrawable_balance', 'pending_balance',),
        }),
        (_('Status'), {
            'fields': ('is_active',),
        }),
        (_('Transaction Summary'), {
            'fields': (
                'total_credited',
                'total_debited',
            ),
        }),
        (_('Timestamps'), {
            'fields': (
                'created_at',
                'updated_at',
            ),
            'classes': ('collapse',),
        }),
    )

    date_hierarchy = 'created_at'
    ordering = ('-withdrawable_balance',)

    actions = [
        'activate_wallets',
        'deactivate_wallets',
    ]

    @admin.action(description=_('Activate selected wallets'))
    def activate_wallets(self, request, queryset):
        """Activate selected wallets."""
        updated = queryset.update(is_active=True)
        self.message_user(request, _(f'{updated} wallet(s) activated.'))

    @admin.action(description=_('Deactivate selected wallets'))
    def deactivate_wallets(self, request, queryset):
        """Deactivate selected wallets."""
        updated = queryset.update(is_active=False)
        self.message_user(request, _(f'{updated} wallet(s) deactivated.'))

    def user_phone(self, obj):
        """Display user phone number."""
        return obj.user.phone_number

    user_phone.short_description = 'Phone'

    def user_name(self, obj):
        """Display user name."""
        return obj.user.full_name

    user_name.short_description = 'User Name'

    def withdrawable_balance_display(self, obj):
        """Display balance with currency."""
        return f"₹{obj.withdrawable_balance:,.2f}"

    withdrawable_balance_display.short_description = 'Withdrawable Balance'


# ============================================================================
# CATEGORY ADMIN
# ============================================================================

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """
    Admin interface for Category model.
    Manage product categories.
    """

    list_display = (
        'name',
        'slug',
        'product_count',
        'is_active',
        'created_at',
    )

    list_filter = (
        'is_active',
        'created_at',
    )

    search_fields = (
        'name',
        'slug',
        'description',
    )

    readonly_fields = (
        'slug',
        'created_at',
        'updated_at',
    )

    fieldsets = (
        (_('Category Information'), {
            'fields': (
                'name',
                'slug',
                'description',
            ),
        }),
        (_('Media'), {
            'fields': ('icon',),
        }),
        (_('Status'), {
            'fields': ('is_active',),
        }),
        (_('Timestamps'), {
            'fields': (
                'created_at',
                'updated_at',
            ),
            'classes': ('collapse',),
        }),
    )

    prepopulated_fields = {'slug': ('name',)}
    ordering = ('name',)

    def product_count(self, obj):
        """Display product count in category."""
        return obj.products.filter(is_active=True).count()

    product_count.short_description = 'Active Products'


# ============================================================================
# PRODUCT ADMIN
# ============================================================================

class ProductInline(admin.TabularInline):
    """
    Inline admin for products within shop profile.
    """
    model = Product
    fields = (
        'name',
        'category',
        'base_price',
        'discount_price',
        'stock_quantity',
        'is_active',
    )
    extra = 0


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """
    Admin interface for Product model.
    Manage inventory and product listings.
    """

    list_display = (
        'name',
        'shop_name',
        'category',
        'current_price_display',
        'discount_percentage_display',
        'stock_status',
        'rating',
        'total_sold',
        'is_active',
        'created_at',
    )

    list_filter = (
        'category',
        'shop__shop_type',
        'is_active',
        'rating',
        'created_at',
    )

    search_fields = (
        'name',
        'description',
        'shop__shop_name',
        'category__name',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
        'rating',
        'total_reviews',
        'total_sold',
        'get_current_price',
        'get_discount_percentage',
    )

    fieldsets = (
        (_('Product Information'), {
            'fields': (
                'name',
                'description',
                'shop',
                'category',
            ),
        }),
        (_('Pricing'), {
            'fields': (
                'base_price',
                'discount_price',
                'get_current_price',
                'get_discount_percentage',
            ),
        }),
        (_('Inventory'), {
            'fields': (
                'unit',
                'stock_quantity',
                'total_sold',
            ),
        }),
        (_('Media'), {
            'fields': ('image',),
        }),
        (_('Performance'), {
            'fields': (
                'rating',
                'total_reviews',
            ),
        }),
        (_('Status'), {
            'fields': ('is_active',),
        }),
        (_('Timestamps'), {
            'fields': (
                'created_at',
                'updated_at',
            ),
            'classes': ('collapse',),
        }),
    )

    date_hierarchy = 'created_at'
    ordering = ('-created_at',)

    actions = [
        'activate_products',
        'deactivate_products',
        'clear_discount',
    ]

    @admin.action(description=_('Activate selected products'))
    def activate_products(self, request, queryset):
        """Activate selected products."""
        updated = queryset.update(is_active=True)
        self.message_user(request, _(f'{updated} product(s) activated.'))

    @admin.action(description=_('Deactivate selected products'))
    def deactivate_products(self, request, queryset):
        """Deactivate selected products."""
        updated = queryset.update(is_active=False)
        self.message_user(request, _(f'{updated} product(s) deactivated.'))

    @admin.action(description=_('Clear discount for selected products'))
    def clear_discount(self, request, queryset):
        """Clear discount prices."""
        updated = queryset.update(discount_price=None)
        self.message_user(request, _(f'Discount cleared for {updated} product(s).'))

    def shop_name(self, obj):
        """Display shop name."""
        return obj.shop.shop_name

    shop_name.short_description = 'Shop'

    def current_price_display(self, obj):
        """Display current price."""
        return f"₹{obj.get_current_price()}"

    current_price_display.short_description = 'Current Price'

    def discount_percentage_display(self, obj):
        """Display discount percentage."""
        discount = obj.get_discount_percentage()
        return f"{discount}%" if discount > 0 else "-"

    discount_percentage_display.short_description = 'Discount'

    def stock_status(self, obj):
        """Display stock status."""
        if obj.is_in_stock():
            return f"✓ {obj.stock_quantity}"
        return f"✗ Out of Stock"

    stock_status.short_description = 'Stock'

    def get_current_price(self, obj):
        """Display current price."""
        return f"₹{obj.get_current_price()}"

    get_current_price.short_description = 'Current Price'

    def get_discount_percentage(self, obj):
        """Display discount percentage."""
        return f"{obj.get_discount_percentage()}%"

    get_discount_percentage.short_description = 'Discount %'
