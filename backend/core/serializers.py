from rest_framework import serializers
from django.core.validators import RegexValidator
from .models import CustomUser, Category, Product, ShopProfile, DeliveryProfile, UserWallet, WalletTransaction, Cart, CartItem, Order, OrderItem, CreditAccount, KYCDocument, Coupon, Notification, SupportTicket, ChatMessage, ProductViewHistory, EMIPlan, EMIInstallment, IoTNode, WeatherData, FarmerReport, VideoCategory, Video, MapConfiguration, MapLandmark, MapZone, DeliveryTracking, AdminApplication


class SendOTPSerializer(serializers.Serializer):
    """
    Serializer for OTP sending endpoint.
    Sends OTP to user's email address for authentication.
    """

    email = serializers.EmailField(
        help_text='Email address to send OTP to',
        trim_whitespace=True,
    )

    def validate_email(self, value):
        """
        Normalize email to lowercase.
        """
        return value.lower().strip()

    def create(self, validated_data):
        """This method is not used for SendOTP."""
        pass

    def update(self, instance, validated_data):
        """This method is not used for SendOTP."""
        pass


class VerifyOTPSerializer(serializers.Serializer):
    """
    Serializer for OTP verification endpoint.
    Validates email and OTP, returns JWT tokens on success.
    """

    email = serializers.EmailField(
        help_text='Email address used to request OTP',
        trim_whitespace=True,
    )

    otp = serializers.CharField(
        max_length=6,
        min_length=6,
        help_text='6-digit OTP received via email',
        trim_whitespace=True,
    )

    def validate_email(self, value):
        """
        Normalize email to lowercase.
        """
        return value.lower().strip()
    
    def validate_otp(self, value):
        """
        Validate OTP is numeric.
        """
        if not value.isdigit():
            raise serializers.ValidationError('OTP must be numeric.')
        return value

    def create(self, validated_data):
        """This method is not used for VerifyOTP."""
        pass

    def update(self, instance, validated_data):
        """This method is not used for VerifyOTP."""
        pass


class PhoneVerificationSerializer(serializers.Serializer):
    """
    Serializer for phone number verification.
    Requires JWT authentication.
    Used to add/update phone number after email authentication.
    """

    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message='Phone number must be entered in format: +999999999. Up to 15 digits allowed.',
        code='invalid_phone'
    )

    phone_number = serializers.CharField(
        max_length=15,
        validators=[phone_regex],
        help_text='Phone number in international format',
        trim_whitespace=True,
    )

    def validate_phone_number(self, value):
        """
        Normalize phone number format.
        """
        value = value.replace(' ', '').replace('-', '')
        if not value.startswith('+'):
            value = f"+{value}"
        return value


class VerifyPhoneOTPSerializer(serializers.Serializer):
    """
    Serializer for phone OTP verification.
    Requires JWT authentication.
    """

    phone_number = serializers.CharField(
        max_length=15,
        help_text='Phone number to verify',
        trim_whitespace=True,
    )

    otp = serializers.CharField(
        max_length=6,
        min_length=6,
        help_text='6-digit OTP',
        trim_whitespace=True,
    )

    def validate_otp(self, value):
        """Validate OTP is numeric."""
        if not value.isdigit():
            raise serializers.ValidationError('OTP must be numeric.')
        return value
        # Remove spaces and dashes
        value = value.replace(' ', '').replace('-', '')
        
        # Ensure it starts with +
        if not value.startswith('+'):
            value = f"+{value}"
        
        return value

    def validate_otp(self, value):
        """
        Ensure OTP is numeric.
        """
        if not value.isdigit():
            raise serializers.ValidationError("OTP must contain only digits.")
        return value

    def create(self, validated_data):
        """
        This method is not used for VerifyOTP.
        """
        pass

    def update(self, instance, validated_data):
        """
        This method is not used for VerifyOTP.
        """
        pass


class UserDetailSerializer(serializers.ModelSerializer):
    """
    Serializer for user detail response after login.
    """

    class Meta:
        model = CustomUser
        fields = [
            'id',
            'phone_number',
            'email',
            'full_name',
            'role',
            'is_phone_verified',
            'is_email_verified',
            'profile_image',
            'created_at',
        ]
        read_only_fields = fields


class TokenResponseSerializer(serializers.Serializer):
    """
    Serializer for JWT token response.
    """

    access = serializers.CharField(
        help_text='JWT Access Token'
    )

    refresh = serializers.CharField(
        help_text='JWT Refresh Token'
    )

    user = UserDetailSerializer(
        help_text='User details'
    )

    message = serializers.CharField(
        help_text='Response message'
    )


class OTPResponseSerializer(serializers.Serializer):
    """
    Serializer for OTP send response.
    """

    success = serializers.BooleanField(
        help_text='Whether OTP was sent successfully'
    )

    message = serializers.CharField(
        help_text='Response message'
    )

    otp = serializers.CharField(
        required=False,
        allow_blank=True,
        help_text='Generated OTP (only in debug mode)'
    )

    request_id = serializers.CharField(
        required=False,
        allow_blank=True,
        help_text='Fast2SMS request ID'
    )


class VerifyOTPResponseSerializer(serializers.Serializer):
    """
    Serializer for OTP verification response.
    """

    success = serializers.BooleanField(
        help_text='Whether OTP verification was successful'
    )

    message = serializers.CharField(
        help_text='Response message'
    )

    access = serializers.CharField(
        required=False,
        allow_blank=True,
        help_text='JWT Access Token'
    )

    refresh = serializers.CharField(
        required=False,
        allow_blank=True,
        help_text='JWT Refresh Token'
    )

    user = UserDetailSerializer(
        required=False,
        help_text='User details'
    )


# ============================================================================
# CATEGORY SERIALIZERS
# ============================================================================

class CategorySerializer(serializers.ModelSerializer):
    """
    Serializer for Category model.
    Used for listing and retrieving product categories.
    """

    product_count = serializers.SerializerMethodField(
        help_text='Total number of products in this category'
    )

    class Meta:
        model = Category
        fields = [
            'id',
            'name',
            'slug',
            'description',
            'icon',
            'is_active',
            'product_count',
            'created_at',
        ]
        read_only_fields = [
            'id',
            'slug',
            'product_count',
            'created_at',
        ]

    def get_product_count(self, obj):
        """Get total products in category."""
        return obj.products.filter(is_active=True).count()


# ============================================================================
# PRODUCT SERIALIZERS
# ============================================================================

class ProductListSerializer(serializers.ModelSerializer):
    """
    Serializer for Product list view.
    Includes essential fields for product listing.
    """

    shop_name = serializers.CharField(
        source='shop.shop_name',
        read_only=True,
        help_text='Shop name'
    )

    category_name = serializers.CharField(
        source='category.name',
        read_only=True,
        help_text='Category name'
    )

    current_price = serializers.SerializerMethodField(
        help_text='Current price (discount_price or base_price)'
    )

    discount_percentage = serializers.SerializerMethodField(
        help_text='Discount percentage'
    )

    is_in_stock = serializers.SerializerMethodField(
        help_text='Whether product is in stock'
    )

    class Meta:
        model = Product
        fields = [
            'id',
            'name',
            'description',
            'shop_name',
            'category_name',
            'base_price',
            'discount_price',
            'current_price',
            'discount_percentage',
            'unit',
            'image',
            'stock_quantity',
            'is_in_stock',
            'rating',
            'total_reviews',
            'total_sold',
            'is_active',
            'created_at',
        ]
        read_only_fields = [
            'id',
            'total_reviews',
            'total_sold',
            'rating',
            'created_at',
        ]

    def get_current_price(self, obj):
        """Get current price."""
        return obj.get_current_price()

    def get_discount_percentage(self, obj):
        """Get discount percentage."""
        return obj.get_discount_percentage()

    def get_is_in_stock(self, obj):
        """Check if product is in stock."""
        return obj.is_in_stock()


class ProductDetailSerializer(serializers.ModelSerializer):
    """
    Serializer for Product detail view.
    Includes all fields and related information.
    """

    shop_id = serializers.IntegerField(
        source='shop.id',
        read_only=True,
        help_text='Shop ID'
    )

    shop_name = serializers.CharField(
        source='shop.shop_name',
        read_only=True,
        help_text='Shop name'
    )

    shop_phone = serializers.CharField(
        source='shop.user.phone_number',
        read_only=True,
        help_text='Shop owner phone'
    )

    shop_type = serializers.CharField(
        source='shop.get_shop_type_display',
        read_only=True,
        help_text='Shop type'
    )

    category_id = serializers.IntegerField(
        source='category.id',
        help_text='Category ID'
    )

    category_name = serializers.CharField(
        source='category.name',
        read_only=True,
        help_text='Category name'
    )

    current_price = serializers.SerializerMethodField(
        help_text='Current price'
    )

    discount_percentage = serializers.SerializerMethodField(
        help_text='Discount percentage'
    )

    is_in_stock = serializers.SerializerMethodField(
        help_text='Stock availability'
    )

    class Meta:
        model = Product
        fields = [
            'id',
            'name',
            'description',
            'shop_id',
            'shop_name',
            'shop_phone',
            'shop_type',
            'category_id',
            'category_name',
            'base_price',
            'discount_price',
            'current_price',
            'discount_percentage',
            'unit',
            'image',
            'stock_quantity',
            'is_in_stock',
            'rating',
            'total_reviews',
            'total_sold',
            'is_active',
            'created_at',
            'updated_at',
        ]


# ============================================================================
# CART & ORDER SERIALIZERS
# ============================================================================

class CartItemSerializer(serializers.ModelSerializer):
    """
    Serializer for Cart Items.
    Calculates dynamic item totals and nests base product details.
    """
    product_detail = ProductListSerializer(source='product', read_only=True)
    item_total = serializers.SerializerMethodField(help_text="Total price for this quantity")

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'product_detail', 'quantity', 'item_total', 'added_at']
        read_only_fields = ['id', 'item_total', 'added_at']

    def get_item_total(self, obj):
        """Calculate total price dynamically based on current discount/base price."""
        return obj.product.get_current_price() * obj.quantity


class CartSerializer(serializers.ModelSerializer):
    """
    Serializer for the Shopping Cart.
    """
    items = CartItemSerializer(many=True, read_only=True)
    total_price = serializers.SerializerMethodField(help_text="Overall total of the cart")

    class Meta:
        model = Cart
        fields = ['id', 'user', 'items', 'total_price', 'created_at']
        read_only_fields = ['id', 'user', 'total_price', 'created_at']

    def get_total_price(self, obj):
        """Calculate the overall total across all items."""
        return sum(item.product.get_current_price() * item.quantity for item in obj.items.all())


class OrderItemSerializer(serializers.ModelSerializer):
    """
    Serializer for items within an Order.
    """
    product_name = serializers.CharField(source='product.name', read_only=True)
    
    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'product_name', 'quantity', 'price']
        read_only_fields = fields


class OrderSerializer(serializers.ModelSerializer):
    """
    Serializer for an Order.
    """
    items = OrderItemSerializer(many=True, read_only=True)
    delivery_boy_details = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'user', 'total_amount', 'status',
            'payment_method', 'transaction_id', 'payment_status',
            'delivery_boy', 'delivery_boy_details',
            'coupon', 'discount_amount',
            'items', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'user', 'total_amount', 'status',
            'payment_status', 'delivery_boy', 'delivery_boy_details',
            'coupon', 'discount_amount',
            'items', 'created_at', 'updated_at'
        ]

    def get_delivery_boy_details(self, obj):
        if obj.delivery_boy:
            return {
                'id': obj.delivery_boy.id,
                'name': obj.delivery_boy.user.full_name,
                'phone': obj.delivery_boy.user.phone_number,
                'vehicle_type': obj.delivery_boy.get_vehicle_type_display(),
                'vehicle_number': obj.delivery_boy.vehicle_number,
            }
        return None


class OrderUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating Order status and payment_status.
    """
    
    class Meta:
        model = Order
        fields = ['status', 'payment_status']


class ProductCreateUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating and updating products.
    Restricts shop field and validates ownership.
    """

    class Meta:
        model = Product
        fields = [
            'shop',
            'name',
            'description',
            'category',
            'base_price',
            'discount_price',
            'unit',
            'image',
            'stock_quantity',
            'is_active',
        ]
        read_only_fields = ['shop']

    def validate_base_price(self, value):
        """Validate base price is positive."""
        if value <= 0:
            raise serializers.ValidationError("Base price must be greater than 0.")
        return value

    def validate_discount_price(self, value):
        """Validate discount price."""
        if value is not None and value <= 0:
            raise serializers.ValidationError("Discount price must be greater than 0.")
        return value

    def validate(self, data):
        """Validate that discount_price is less than base_price."""
        base_price = data.get('base_price')
        discount_price = data.get('discount_price')

        if discount_price and base_price and discount_price >= base_price:
            raise serializers.ValidationError(
                "Discount price must be less than base price."
            )

        return data

    def validate_stock_quantity(self, value):
        """Validate stock quantity is non-negative."""
        if value < 0:
            raise serializers.ValidationError("Stock quantity cannot be negative.")
        return value


# ============================================================================
# PROFILE & WALLET SERIALIZERS
# ============================================================================

class WalletTransactionSerializer(serializers.ModelSerializer):
    """
    Serializer for Wallet Transaction passbook entries.
    """
    class Meta:
        model = WalletTransaction
        fields = ['id', 'amount', 'transaction_type', 'description', 'reference_order', 'created_at']
        read_only_fields = fields


class UserWalletSerializer(serializers.ModelSerializer):
    """
    Serializer for UserWallet.
    All fields are read-only to prevent manual balance manipulation.
    """
    recent_transactions = serializers.SerializerMethodField()
    
    class Meta:
        model = UserWallet
        fields = [
            'balance',
            'is_active',
            'total_credited',
            'total_debited',
            'recent_transactions',
            'created_at',
            'updated_at',
        ]
        # Strictly read-only to prevent user tampering
        read_only_fields = fields

    def get_recent_transactions(self, obj):
        transactions = obj.transactions.all()[:10]
        return WalletTransactionSerializer(transactions, many=True).data


class ShopProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for ShopProfile.
    Excludes user field (handled in view) and locks performance/verification stats.
    """
    
    class Meta:
        model = ShopProfile
        fields = [
            'id',
            'shop_name',
            'shop_type',
            'description',
            'address',
            'latitude',
            'longitude',
            'is_verified',
            'is_active',
            'rating',
            'total_reviews',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'is_verified',
            'rating',
            'total_reviews',
            'created_at',
            'updated_at',
        ]


class DeliveryProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for DeliveryProfile.
    Excludes user field and locks performance/earnings stats.
    """
    
    class Meta:
        model = DeliveryProfile
        fields = [
            'id',
            'vehicle_type',
            'vehicle_number',
            'current_latitude',
            'current_longitude',
            'is_available',
            'total_deliveries',
            'rating',
            'total_earnings',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'total_deliveries',
            'rating',
            'total_earnings',
            'created_at',
            'updated_at',
        ]


class CreditAccountSerializer(serializers.ModelSerializer):
    """
    Serializer for Digital Khata / Credit Account.
    """
    buyer_name = serializers.CharField(source='buyer.full_name', read_only=True)
    shop_name = serializers.CharField(source='shop.shop_name', read_only=True)

    class Meta:
        model = CreditAccount
        fields = ['id', 'buyer', 'buyer_name', 'shop', 'shop_name', 'credit_limit', 'current_balance', 'created_at', 'updated_at']
        read_only_fields = fields


class KYCDocumentSerializer(serializers.ModelSerializer):
    """
    Serializer for KYC Document.
    """
    class Meta:
        model = KYCDocument
        fields = [
            'id', 'user', 'aadhaar_number', 'pan_number', 
            'bank_account_number', 'ifsc_code', 'upi_id', 
            'verification_status', 'admin_remarks', 
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'verification_status', 'admin_remarks', 'created_at', 'updated_at']


class CouponSerializer(serializers.ModelSerializer):
    """
    Serializer for Coupon.
    """
    class Meta:
        model = Coupon
        fields = '__all__'


class NotificationSerializer(serializers.ModelSerializer):
    """
    Serializer for Notification.
    """
    class Meta:
        model = Notification
        fields = [
            'id', 'user', 'title', 'message', 'notification_type', 
            'priority', 'is_read', 'created_at'
        ]
        read_only_fields = fields


class ChatMessageSerializer(serializers.ModelSerializer):
    """
    Serializer for ChatMessage.
    """
    sender_name = serializers.CharField(source='sender.full_name', read_only=True)
    
    class Meta:
        model = ChatMessage
        fields = ['id', 'ticket', 'sender', 'sender_name', 'message', 'created_at']
        read_only_fields = ['id', 'ticket', 'sender', 'sender_name', 'created_at']


class SupportTicketSerializer(serializers.ModelSerializer):
    """
    Serializer for SupportTicket.
    """
    messages = ChatMessageSerializer(many=True, read_only=True)
    
    class Meta:
        model = SupportTicket
        fields = ['id', 'user', 'subject', 'status', 'messages', 'created_at', 'updated_at']
        read_only_fields = ['id', 'user', 'messages', 'created_at', 'updated_at']


class ProductViewHistorySerializer(serializers.ModelSerializer):
    """
    Serializer for ProductViewHistory.
    """
    class Meta:
        model = ProductViewHistory
        fields = ['id', 'user', 'product', 'viewed_at']
        read_only_fields = fields


class EMIInstallmentSerializer(serializers.ModelSerializer):
    """
    Serializer for single EMI installments.
    """
    class Meta:
        model = EMIInstallment
        fields = ['id', 'installment_number', 'due_date', 'amount_due', 'status', 'paid_on']
        read_only_fields = fields


class EMIPlanSerializer(serializers.ModelSerializer):
    """
    Serializer for EMI plans with nested installments.
    """
    installments = EMIInstallmentSerializer(many=True, read_only=True)
    
    class Meta:
        model = EMIPlan
        fields = ['id', 'order', 'buyer', 'total_amount', 'emi_months', 'monthly_installment', 'status', 'created_at', 'installments']
        read_only_fields = fields


class IoTNodeSerializer(serializers.ModelSerializer):
    """
    Serializer for IoT Nodes.
    """
    class Meta:
        model = IoTNode
        fields = '__all__'


class WeatherDataSerializer(serializers.ModelSerializer):
    """
    Serializer for Weather Data from IoT nodes.
    """
    class Meta:
        model = WeatherData
        fields = '__all__'


class FarmerReportSerializer(serializers.ModelSerializer):
    """
    Serializer for manual Farmer Field Reports.
    """
    farmer_name = serializers.CharField(source='farmer.full_name', read_only=True)
    class Meta:
        model = FarmerReport
        fields = ['id', 'farmer', 'farmer_name', 'crop_name', 'issue_description', 'image', 'reported_at']
        read_only_fields = ['id', 'farmer', 'farmer_name', 'reported_at']


class VideoSerializer(serializers.ModelSerializer):
    """
    Serializer for educational YouTube videos.
    """
    class Meta:
        model = Video
        fields = '__all__'


class VideoCategorySerializer(serializers.ModelSerializer):
    """
    Serializer for video categories, including nested videos.
    """
    videos = VideoSerializer(many=True, read_only=True)
    class Meta:
        model = VideoCategory
        fields = ['id', 'name', 'description', 'videos']


class MapConfigurationSerializer(serializers.ModelSerializer):
    """
    Serializer for GIS Map Configuration.
    """
    class Meta:
        model = MapConfiguration
        fields = '__all__'


class MapLandmarkSerializer(serializers.ModelSerializer):
    """
    Serializer for Map Landmarks.
    """
    class Meta:
        model = MapLandmark
        fields = '__all__'


class MapZoneSerializer(serializers.ModelSerializer):
    """
    Serializer for Map Zones (Polygons).
    """
    class Meta:
        model = MapZone
        fields = '__all__'


class DeliveryTrackingSerializer(serializers.ModelSerializer):
    """
    Serializer for Live Delivery Tracking.
    """
    class Meta:
        model = DeliveryTracking
        fields = '__all__'
        read_only_fields = ['id', 'last_updated']


class AdminApplicationSerializer(serializers.ModelSerializer):
    """
    Serializer for Admin Applications.
    """
    applicant_name = serializers.CharField(source='applicant.full_name', read_only=True)
    applicant_email = serializers.CharField(source='applicant.email', read_only=True)

    class Meta:
        model = AdminApplication
        fields = ['id', 'applicant', 'applicant_name', 'applicant_email', 'test_score', 'interview_date', 'status', 'admin_remarks', 'applied_on']
        read_only_fields = ['id', 'applicant', 'applicant_name', 'applicant_email', 'test_score', 'interview_date', 'status', 'admin_remarks', 'applied_on']
