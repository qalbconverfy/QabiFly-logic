from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated, BasePermission
from rest_framework.exceptions import ValidationError, PermissionDenied
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import viewsets, mixins
from rest_framework.views import APIView
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.pagination import PageNumberPagination
from django_filters.rest_framework import DjangoFilterBackend
from django.conf import settings
from django.utils import timezone
from django.db import transaction
from django.db.models import Q, Count
from decimal import Decimal
from datetime import timedelta
import logging

from .serializers import (
    SendOTPSerializer,
    VerifyOTPSerializer,
    PhoneVerificationSerializer,
    VerifyPhoneOTPSerializer,
    OTPResponseSerializer,
    VerifyOTPResponseSerializer,
    UserDetailSerializer,
    CategorySerializer,
    ProductListSerializer,
    ProductDetailSerializer,
    ProductCreateUpdateSerializer,
    ShopProfileSerializer,
    DeliveryProfileSerializer,
    UserWalletSerializer,
    CartSerializer,
    OrderSerializer,
    OrderUpdateSerializer,
    KYCDocumentSerializer,
    CouponSerializer,
    NotificationSerializer,
    SupportTicketSerializer,
    ChatMessageSerializer,
    ProductViewHistorySerializer,
    EMIPlanSerializer,
    EMIInstallmentSerializer,
    IoTNodeSerializer,
    WeatherDataSerializer,
    FarmerReportSerializer,
    VideoCategorySerializer,
    VideoSerializer,
    MapConfigurationSerializer,
    MapLandmarkSerializer,
    MapZoneSerializer,
    DeliveryTrackingSerializer,
    AdminApplicationSerializer,
)
from .models import CustomUser, Category, Product, ShopProfile, DeliveryProfile, UserWallet, Cart, CartItem, Order, OrderItem, WalletTransaction, CreditAccount, KYCDocument, Coupon, Notification, SupportTicket, ChatMessage, ProductViewHistory, EMIPlan, EMIInstallment, IoTNode, WeatherData, FarmerReport, VideoCategory, Video, MapConfiguration, MapLandmark, MapZone, DeliveryTracking, AdminApplication
from .utils import (
    send_email_otp_complete,
    verify_email_otp,
    send_phone_otp_complete,
    verify_phone_otp,
    check_otp_rate_limit,
)

logger = logging.getLogger(__name__)


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_tokens_for_user(user):
    """
    Generate JWT tokens for authenticated user.
    
    Args:
        user: CustomUser instance
    
    Returns:
        dict: Dictionary containing access and refresh tokens
    """
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


# ============================================================================
# OTP SEND ENDPOINT
# ============================================================================

@api_view(['POST'])
@permission_classes([AllowAny])
def send_otp_view(request):
    """
    Send OTP to user's email address.
    
    Request body:
        {
            "email": "user@example.com"
        }
    
    Response:
        {
            "success": true,
            "message": "OTP sent to your email",
            "otp": "123456" (only in DEBUG mode)
        }
    """
    
    try:
        serializer = SendOTPSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(
                {
                    'success': False,
                    'message': 'Invalid request',
                    'errors': serializer.errors,
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        email = serializer.validated_data['email']
        
        # Check rate limiting (max 5 requests per 5 minutes)
        rate_limit_check = check_otp_rate_limit('email', email, max_attempts=5)
        
        if rate_limit_check['rate_limited']:
            return Response(
                {
                    'success': False,
                    'message': rate_limit_check['message'],
                },
                status=status.HTTP_429_TOO_MANY_REQUESTS
            )
        
        # Send OTP
        otp_response = send_email_otp_complete(email)
        
        # Determine status code based on success
        status_code = status.HTTP_200_OK if otp_response['success'] else status.HTTP_400_BAD_REQUEST
        
        logger.info(f"OTP send attempt for {email}: {otp_response['success']}")
        
        return Response(otp_response, status=status_code)
    
    except Exception as e:
        logger.error(f"Error in send_otp_view: {str(e)}")
        return Response(
            {
                'success': False,
                'message': 'An error occurred while sending OTP. Please try again.',
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# ============================================================================
# OTP VERIFY ENDPOINT
# ============================================================================

@api_view(['POST'])
@permission_classes([AllowAny])
def verify_otp_view(request):
    """
    Verify OTP and return JWT tokens on success.
    Creates new user if not exists.
    
    Request body:
        {
            "email": "user@example.com",
            "otp": "123456"
        }
    
    Response (Success):
        {
            "success": true,
            "message": "OTP verified successfully",
            "access": "jwt_access_token",
            "refresh": "jwt_refresh_token",
            "user": {
                "id": 1,
                "email": "user@example.com",
                "full_name": "User Name",
                "role": "BUYER",
                ...
            }
        }
    """
    
    try:
        serializer = VerifyOTPSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(
                {
                    'success': False,
                    'message': 'Invalid request',
                    'errors': serializer.errors,
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        email = serializer.validated_data['email']
        provided_otp = serializer.validated_data['otp']
        
        # Verify OTP
        verify_response = verify_email_otp(email, provided_otp)
        
        if not verify_response['success']:
            logger.warning(f"OTP verification failed for {email}")
            return Response(
                verify_response,
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # OTP is correct, get or create user
        try:
            user = CustomUser.objects.get(email=email)
            is_new_user = False
        except CustomUser.DoesNotExist:
            # Create new user with email
            user = CustomUser.objects.create_user(
                email=email,
                full_name=email.split('@')[0],  # Default name from email (user can update later)
                role='BUYER',  # Default role
            )
            is_new_user = True
            logger.info(f"New user created: {email}")
        
        # Update last login and mark email as verified
        user.update_last_login()
        user.mark_email_verified()
        
        # Generate JWT tokens
        tokens = get_tokens_for_user(user)
        
        # Prepare user data
        user_data = UserDetailSerializer(user).data
        
        response_data = {
            'success': True,
            'message': 'OTP verified successfully' if not is_new_user else 'User created and logged in successfully',
            'access': tokens['access'],
            'refresh': tokens['refresh'],
            'user': user_data,
        }
        
        logger.info(f"Successful OTP verification for {email}")
        
        return Response(response_data, status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.error(f"Error in verify_otp_view: {str(e)}")
        return Response(
            {
                'success': False,
                'message': 'An error occurred during OTP verification. Please try again.',
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# ============================================================================
# PHONE VERIFICATION ENDPOINTS (SECONDARY VERIFICATION)
# ============================================================================

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_phone_otp_view(request):
    """
    Send OTP to user's phone number (requires JWT authentication).
    User must be logged in via email first.
    
    Request body:
        {
            "phone_number": "+919876543210"
        }
    
    Response:
        {
            "success": true,
            "message": "OTP sent to your phone",
            "otp": "123456" (only in DEBUG mode)
        }
    """
    
    try:
        serializer = PhoneVerificationSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(
                {
                    'success': False,
                    'message': 'Invalid request',
                    'errors': serializer.errors,
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        phone_number = serializer.validated_data['phone_number']
        
        # Send OTP to phone
        otp_response = send_phone_otp_complete(phone_number)
        
        status_code = status.HTTP_200_OK if otp_response['success'] else status.HTTP_400_BAD_REQUEST
        logger.info(f"Phone OTP send for {request.user.email}: {otp_response['success']}")
        
        return Response(otp_response, status=status_code)
    
    except Exception as e:
        logger.error(f"Error in send_phone_otp_view: {str(e)}")
        return Response(
            {
                'success': False,
                'message': 'An error occurred while sending OTP. Please try again.',
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def verify_phone_otp_view(request):
    """
    Verify phone OTP and update user's phone number (requires JWT authentication).
    
    Request body:
        {
            "phone_number": "+919876543210",
            "otp": "123456"
        }
    
    Response:
        {
            "success": true,
            "message": "Phone number verified successfully",
            "user": { ... }
        }
    """
    
    try:
        serializer = VerifyPhoneOTPSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(
                {
                    'success': False,
                    'message': 'Invalid request',
                    'errors': serializer.errors,
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        phone_number = serializer.validated_data['phone_number']
        provided_otp = serializer.validated_data['otp']
        
        # Verify OTP
        verify_response = verify_phone_otp(phone_number, provided_otp)
        
        if not verify_response['success']:
            logger.warning(f"Phone OTP verification failed for {phone_number}")
            return Response(
                verify_response,
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Update user's phone number and mark as verified
        user = request.user
        user.phone_number = phone_number
        user.mark_phone_verified()
        user.save()
        
        user_data = UserDetailSerializer(user).data
        
        response_data = {
            'success': True,
            'message': 'Phone number verified successfully',
            'user': user_data,
        }
        
        logger.info(f"Phone verified for {user.email}")
        
        return Response(response_data, status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.error(f"Error in verify_phone_otp_view: {str(e)}")
        return Response(
            {
                'success': False,
                'message': 'An error occurred during phone verification. Please try again.',
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# ============================================================================
# HEALTH CHECK ENDPOINT
# ============================================================================

@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """
    Health check endpoint for monitoring.
    """
    return Response(
        {
            'status': 'healthy',
            'message': 'QabiFly API is running',
        },
        status=status.HTTP_200_OK
    )


# ============================================================================
# PROFILE & DASHBOARD ENDPOINTS
# ============================================================================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_dashboard_view(request):
    """
    Get the authenticated user's dashboard data including details,
    wallet balance, and role-specific profile (Shop or Delivery).
    """
    user = request.user
    
    # Get or create the user's wallet safely
    wallet, _ = UserWallet.objects.get_or_create(user=user)
    
    response_data = {
        'user': UserDetailSerializer(user).data,
        'wallet': UserWalletSerializer(wallet).data,
        'profile': None
    }
    
    # Conditionally attach profile data based on role
    if user.is_shopkeeper:
        try:
            response_data['profile'] = ShopProfileSerializer(user.shop_profile).data
        except ShopProfile.DoesNotExist:
            pass # Profile not created yet
            
    elif user.is_delivery_boy:
        try:
            response_data['profile'] = DeliveryProfileSerializer(user.delivery_profile).data
        except DeliveryProfile.DoesNotExist:
            pass # Profile not created yet
            
    return Response(response_data, status=status.HTTP_200_OK)


@api_view(['GET', 'POST', 'PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def manage_shop_profile_view(request):
    """
    GET: Retrieve the user's shop profile.
    POST/PUT/PATCH: Create or update the user's shop profile.
    """
    user = request.user
    
    if not user.is_shopkeeper:
        return Response(
            {'error': 'You do not have the Shopkeeper role.'},
            status=status.HTTP_403_FORBIDDEN
        )
        
    try:
        profile = user.shop_profile
    except ShopProfile.DoesNotExist:
        profile = None
        
    if request.method == 'GET':
        if not profile:
            return Response({'error': 'Shop profile not created yet.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(ShopProfileSerializer(profile).data, status=status.HTTP_200_OK)
        
    # Handle POST, PUT, PATCH
    is_partial = request.method == 'PATCH'
    serializer = ShopProfileSerializer(profile, data=request.data, partial=is_partial)
    
    if serializer.is_valid():
        # Force assignment to request.user to prevent impersonation
        serializer.save(user=user)
        return Response(
            serializer.data, 
            status=status.HTTP_201_CREATED if not profile else status.HTTP_200_OK
        )
        
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'POST', 'PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def manage_delivery_profile_view(request):
    """
    GET: Retrieve the user's delivery profile.
    POST/PUT/PATCH: Create or update the user's delivery profile.
    """
    user = request.user
    
    if not user.is_delivery_boy:
        return Response(
            {'error': 'You do not have the Delivery Boy role.'},
            status=status.HTTP_403_FORBIDDEN
        )
        
    try:
        profile = user.delivery_profile
    except DeliveryProfile.DoesNotExist:
        profile = None
        
    if request.method == 'GET':
        if not profile:
            return Response({'error': 'Delivery profile not created yet.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(DeliveryProfileSerializer(profile).data, status=status.HTTP_200_OK)
        
    # Handle POST, PUT, PATCH
    is_partial = request.method == 'PATCH'
    serializer = DeliveryProfileSerializer(profile, data=request.data, partial=is_partial)
    
    if serializer.is_valid():
        # Force assignment to request.user
        serializer.save(user=user)
        
        # Optional: You can also update the delivery boy's location explicitly here if needed
        if 'current_latitude' in serializer.validated_data and 'current_longitude' in serializer.validated_data:
            logger.info(f"Delivery Boy {user.email} location updated.")
            
        return Response(
            serializer.data, 
            status=status.HTTP_201_CREATED if not profile else status.HTTP_200_OK
        )
        
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ============================================================================
# PERMISSIONS
# ============================================================================

class IsShopkeeperOwner(BasePermission):
    """
    Permission to check if user is the shopkeeper owner of a product.
    """

    def has_object_permission(self, request, view, obj):
        """
        Check if user owns the shop that owns this product.
        """
        if request.method in ['GET', 'HEAD', 'OPTIONS']:
            return True
        
        # For write operations, check ownership
        return obj.shop.user == request.user


class IsShopkeeperRole(BasePermission):
    """
    Permission to check if user is a shopkeeper.
    """

    def has_permission(self, request, view):
        """
        Check if user has shopkeeper role.
        """
        return request.user and request.user.is_authenticated and request.user.is_shopkeeper


class IsDeliveryBoyRole(BasePermission):
    """
    Permission to check if user is a delivery boy.
    """

    def has_permission(self, request, view):
        """
        Check if user has delivery boy role.
        """
        return request.user and request.user.is_authenticated and request.user.is_delivery_boy


class IsAdminRole(BasePermission):
    """
    Permission to check if user is an administrator.
    """

    def has_permission(self, request, view):
        """
        Check if user has admin role.
        """
        return request.user and request.user.is_authenticated and getattr(request.user, 'is_admin_user', False)


# ============================================================================
# PAGINATION
# ============================================================================

class ProductPagination(PageNumberPagination):
    """
    Custom pagination for products.
    """
    page_size = 20
    page_size_query_param = 'page_size'
    page_size_query_max_limit = 100


# ============================================================================
# CATEGORY VIEWSET
# ============================================================================

class CategoryViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing product categories.
    - LIST/RETRIEVE: Any user can view categories
    - CREATE/UPDATE/DELETE: Shopkeepers can manage categories
    """

    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer
    lookup_field = 'slug'
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']

    def get_permissions(self):
        """
        Override permissions based on action.
        """
        if self.action in ['list', 'retrieve']:
            return [AllowAny()]
        return [IsAuthenticated(), IsShopkeeperRole()]


# ============================================================================
# PRODUCT VIEWSET
# ============================================================================

class ProductViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing products.
    - LIST/RETRIEVE: Any user can view products
    - CREATE/UPDATE/DELETE: Only the shopkeeper owner can manage their products
    """

    queryset = Product.objects.select_related('shop', 'category').filter(is_active=True)
    permission_classes = [IsAuthenticated]
    pagination_class = ProductPagination
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['category', 'shop', 'is_active']
    search_fields = ['name', 'description', 'category__name']
    ordering_fields = ['created_at', 'base_price', 'rating']
    ordering = ['-created_at']

    def get_serializer_class(self):
        """
        Return appropriate serializer based on action.
        """
        if self.action == 'retrieve':
            return ProductDetailSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return ProductCreateUpdateSerializer
        else:  # list
            return ProductListSerializer

    def get_permissions(self):
        """
        Override permissions based on action.
        """
        if self.action in ['list', 'retrieve', 'recommendations']:
            return [AllowAny()]
        elif self.action in ['create']:
            return [IsAuthenticated(), IsShopkeeperRole()]
        elif self.action in ['update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), IsShopkeeperOwner()]
        return super().get_permissions()

    def get_queryset(self):
        """
        Filter queryset based on user role.
        """
        queryset = super().get_queryset()
        
        # For create/update/delete, only show user's products
        if self.action in ['list'] and self.request.user.is_authenticated:
            user = self.request.user
            if user.is_shopkeeper and hasattr(user, 'shop_profile'):
                queryset = queryset.filter(shop=user.shop_profile)
        
        return queryset

    def perform_create(self, serializer):
        """
        Override create to automatically set shop to the user's shop.
        """
        user = self.request.user
        if not user.is_shopkeeper:
            raise ValidationError({"detail": "Only shopkeepers can create products."})
            
        try:
            shop_profile = user.shop_profile
            serializer.save(shop=shop_profile)
        except ShopProfile.DoesNotExist:
            raise ValidationError({"shop": "You must create a shop profile before adding products."})

    def perform_update(self, serializer):
        """
        Override update to maintain shop integrity.
        """
        serializer.save()

    def perform_destroy(self, instance):
        """
        Override destroy to soft-delete (mark as inactive).
        """
        instance.is_active = False
        instance.save()
        logger.info(f"Product {instance.id} marked as inactive by {self.request.user.phone_number}")

    @action(detail=True, methods=['post'])
    def record_view(self, request, pk=None):
        """Record that the current user viewed this product."""
        product = self.get_object()
        if request.user.is_authenticated:
            ProductViewHistory.objects.create(user=request.user, product=product)
        return Response({'status': 'View recorded'}, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'])
    def recommendations(self, request):
        """Return recommendations: recently viewed, trending, and similar products."""
        # 1. Trending (top 5 viewed)
        trending_qs = Product.objects.filter(is_active=True).annotate(
            view_count=Count('views')
        ).order_by('-view_count')[:5]
        trending = ProductListSerializer(trending_qs, many=True, context=self.get_serializer_context()).data

        # 2. Recently Viewed (unique, last 5)
        recently_viewed = []
        if request.user.is_authenticated:
            history = ProductViewHistory.objects.filter(user=request.user).select_related('product', 'product__shop', 'product__category').order_by('-viewed_at')
            seen_ids = set()
            recent_products = []
            for item in history:
                if item.product_id not in seen_ids and item.product.is_active:
                    recent_products.append(item.product)
                    seen_ids.add(item.product_id)
                if len(recent_products) == 5:
                    break
            recently_viewed = ProductListSerializer(recent_products, many=True, context=self.get_serializer_context()).data

        # 3. Similar (same category)
        similar = []
        product_id = request.query_params.get('product_id')
        if product_id:
            try:
                base_product = Product.objects.get(id=product_id)
                similar_qs = Product.objects.filter(
                    category=base_product.category, 
                    is_active=True
                ).exclude(id=base_product.id).order_by('-rating')[:5]
                similar = ProductListSerializer(similar_qs, many=True, context=self.get_serializer_context()).data
            except Product.DoesNotExist:
                pass

        return Response({
            'trending': trending,
            'recently_viewed': recently_viewed,
            'similar': similar
        }, status=status.HTTP_200_OK)


# ============================================================================
# CART VIEWSET
# ============================================================================

class CartViewSet(viewsets.ViewSet):
    """
    ViewSet for users to manage their active shopping cart.
    """
    permission_classes = [IsAuthenticated]

    def _get_cart(self, user):
        cart, _ = Cart.objects.get_or_create(user=user)
        return cart

    def list(self, request):
        """View the current user's cart."""
        cart = self._get_cart(request.user)
        serializer = CartSerializer(cart)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=False, methods=['post'])
    def add_item(self, request):
        """Add an item or increase its quantity in the cart."""
        product_id = request.data.get('product_id')
        quantity = int(request.data.get('quantity', 1))

        if quantity <= 0:
            raise ValidationError({"quantity": "Quantity must be at least 1."})

        try:
            product = Product.objects.get(id=product_id, is_active=True)
        except Product.DoesNotExist:
            raise ValidationError({"product_id": "Product not found or inactive."})

        # Database lock (select_for_update) to prevent mixed-cart race conditions
        with transaction.atomic():
            cart, _ = Cart.objects.select_for_update().get_or_create(user=request.user)
            
            # Strict Single-Shop Check
            first_item = cart.items.first()
            if first_item and first_item.product.shop != product.shop:
                raise ValidationError({"detail": "You can only add items from one shop at a time. Please clear your cart first."})

            # Check against stock
            cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
            new_quantity = quantity if created else cart_item.quantity + quantity

            if new_quantity > product.stock_quantity:
                raise ValidationError({"detail": f"Only {product.stock_quantity} unit(s) available in stock."})

            cart_item.quantity = new_quantity
            cart_item.save()

            return Response(CartSerializer(cart).data, status=status.HTTP_200_OK)

    @action(detail=False, methods=['put'])
    def update_item(self, request):
        """Set the exact quantity of an existing item in the cart."""
        cart = self._get_cart(request.user)
        cart_item_id = request.data.get('item_id')
        quantity = int(request.data.get('quantity', 1))

        try:
            cart_item = CartItem.objects.get(id=cart_item_id, cart=cart)
        except CartItem.DoesNotExist:
            raise ValidationError({"item_id": "Item not found in your cart."})

        if quantity <= 0:
            cart_item.delete()
            return Response(CartSerializer(cart).data, status=status.HTTP_200_OK)

        if quantity > cart_item.product.stock_quantity:
            raise ValidationError({"detail": f"Only {cart_item.product.stock_quantity} unit(s) available in stock."})

        cart_item.quantity = quantity
        cart_item.save()

        return Response(CartSerializer(cart).data, status=status.HTTP_200_OK)

    @action(detail=False, methods=['delete'])
    def remove_item(self, request):
        """Remove an item entirely from the cart."""
        cart = self._get_cart(request.user)
        cart_item_id = request.data.get('item_id')

        try:
            cart_item = CartItem.objects.get(id=cart_item_id, cart=cart)
            cart_item.delete()
        except CartItem.DoesNotExist:
            raise ValidationError({"item_id": "Item not found in your cart."})

        return Response(CartSerializer(cart).data, status=status.HTTP_200_OK)

    @action(detail=False, methods=['post'])
    def apply_coupon(self, request):
        """Apply/Preview a coupon code."""
        coupon_code = request.data.get('coupon_code')
        if not coupon_code:
            raise ValidationError({"coupon_code": "Coupon code is required."})

        cart = self._get_cart(request.user)
        items = cart.items.all()
        if not items.exists():
            raise ValidationError({"detail": "Your cart is empty."})

        subtotal = sum(item.product.get_current_price() * item.quantity for item in items)
        
        try:
            coupon = Coupon.objects.get(code=coupon_code)
        except Coupon.DoesNotExist:
            raise ValidationError({"coupon_code": "Invalid coupon code."})

        now = timezone.now()
        if not coupon.active:
            raise ValidationError({"coupon_code": "This coupon is no longer active."})
        if coupon.valid_from > now:
            raise ValidationError({"coupon_code": "This coupon is not yet valid."})
        if coupon.valid_to < now:
            raise ValidationError({"coupon_code": "This coupon has expired."})
        if coupon.times_used >= coupon.usage_limit:
            raise ValidationError({"coupon_code": "This coupon's usage limit has been reached."})
        if subtotal < coupon.min_order_amount:
            raise ValidationError({"coupon_code": f"Minimum order amount of ₹{coupon.min_order_amount} is required."})

        discount = Decimal('0.00')
        if coupon.discount_type == 'FIXED':
            discount = coupon.discount_value
        elif coupon.discount_type == 'PERCENTAGE':
            discount = (subtotal * coupon.discount_value / Decimal('100.00')).quantize(Decimal('0.01'))
            if coupon.max_discount_amount and discount > coupon.max_discount_amount:
                discount = coupon.max_discount_amount
        
        if discount > subtotal:
            discount = subtotal

        new_total = subtotal - discount

        return Response({
            "subtotal": subtotal,
            "discount_amount": discount,
            "new_total": new_total,
            "coupon_code": coupon.code
        }, status=status.HTTP_200_OK)


# ============================================================================
# CHECKOUT VIEW
# ============================================================================

class CheckoutAPIView(APIView):
    """
    API View to handle the checkout process and create an order.
    """
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        user = request.user
        
        payment_method = request.data.get('payment_method', 'COD').upper()
        transaction_id = request.data.get('transaction_id', '')
        coupon_code = request.data.get('coupon_code', '')

        if payment_method not in ['COD', 'UPI', 'UDHAAR', 'EMI']:
            raise ValidationError({"payment_method": "Invalid payment method. Choose COD, UPI, UDHAAR, or EMI."})

        if payment_method == 'UPI' and not transaction_id:
            raise ValidationError({"transaction_id": "Transaction ID is required for UPI payments."})
            
        try:
            cart = Cart.objects.get(user=user)
        except Cart.DoesNotExist:
            raise ValidationError({"detail": "You do not have an active cart."})

        items = cart.items.all()
        if not items.exists():
            raise ValidationError({"detail": "Your cart is empty."})

        # Pre-validate stock availability
        for item in items:
            if item.quantity > item.product.stock_quantity:
                raise ValidationError({
                    "detail": f"Not enough stock for '{item.product.name}'. Available: {item.product.stock_quantity}"
                })

        # Initialize order
        order = Order.objects.create(
            user=user, 
            total_amount=0,
            payment_method=payment_method,
            transaction_id=transaction_id if payment_method == 'UPI' else None,
            payment_status='PENDING'
        )
        total_amount = 0

        # Process items, deduct stock, and lock in the price
        for item in items:
            price = item.product.get_current_price()
            OrderItem.objects.create(order=order, product=item.product, quantity=item.quantity, price=price)
            total_amount += price * item.quantity
            
            # Safely reduce stock (Atomic state ensures this fully rolls back if a failure occurs)
            item.product.reduce_stock(item.quantity)

        # ==========================================================
        # COUPON LOGIC
        # ==========================================================
        discount_amount = Decimal('0.00')
        coupon = None
        if coupon_code:
            try:
                coupon = Coupon.objects.get(code=coupon_code)
                now = timezone.now()
                if not coupon.active or coupon.valid_from > now or coupon.valid_to < now or coupon.times_used >= coupon.usage_limit:
                    raise ValidationError({"coupon_code": "Coupon is invalid or expired."})
                if total_amount < coupon.min_order_amount:
                    raise ValidationError({"coupon_code": f"Minimum order amount of ₹{coupon.min_order_amount} is required for this coupon."})
                
                if coupon.discount_type == 'FIXED':
                    discount_amount = coupon.discount_value
                elif coupon.discount_type == 'PERCENTAGE':
                    discount_amount = (total_amount * coupon.discount_value / Decimal('100.00')).quantize(Decimal('0.01'))
                    if coupon.max_discount_amount and discount_amount > coupon.max_discount_amount:
                        discount_amount = coupon.max_discount_amount
                
                if discount_amount > total_amount:
                    discount_amount = total_amount
                    
                coupon.times_used += 1
                coupon.save(update_fields=['times_used'])
            except Coupon.DoesNotExist:
                raise ValidationError({"coupon_code": "Invalid coupon code."})

        final_total = total_amount - discount_amount

        # ==========================================================
        # EMI LOGIC VALIDATION
        # ==========================================================
        if payment_method == 'EMI':
            if final_total < Decimal(settings.EMI_MIN_AMOUNT):
                raise ValidationError({"detail": f"EMI is only available for orders of ₹{settings.EMI_MIN_AMOUNT} and above."})
            emi_months_str = request.data.get('emi_months')
            if not emi_months_str:
                raise ValidationError({"emi_months": "emi_months is required for EMI payments."})
            try:
                emi_months = int(emi_months_str)
            except ValueError:
                raise ValidationError({"emi_months": "emi_months must be a valid integer."})
            if not (3 <= emi_months <= 24):
                raise ValidationError({"emi_months": "EMI duration must be between 3 and 24 months."})

        # ==========================================================
        # UDHAAR (DIGITAL KHATA) LOGIC
        # ==========================================================
        if payment_method == 'UDHAAR':
            first_item = items.first()
            if not first_item or not first_item.product.shop:
                raise ValidationError({"detail": "Cannot process Udhaar: Shop not found for the cart items."})
                
            shop = first_item.product.shop
            
            # Guarantee strict single-shop logic to securely assign credit responsibility
            for item in items:
                if item.product.shop != shop:
                    raise ValidationError({"detail": "Udhaar can only be used for items from a single shop per order."})

            # KYC Gating Logic for Udhaar
            udhaar_limit = Decimal('0.00')
            if hasattr(user, 'kyc_document') and user.kyc_document.verification_status == 'APPROVED':
                udhaar_limit = Decimal(settings.MAX_UDHAAR_LIMIT)
            
            if udhaar_limit == Decimal('0.00'):
                raise ValidationError({"detail": "KYC verification is required to use Udhaar. Your current limit is ₹0."})

            credit_account, _ = CreditAccount.objects.get_or_create(
                buyer=user,
                shop=shop,
                defaults={'credit_limit': udhaar_limit, 'current_balance': Decimal('0.00')}
            )

            if credit_account.current_balance + final_total > credit_account.credit_limit:
                raise ValidationError({"detail": f"Credit limit of ₹{credit_account.credit_limit} exceeded. Current balance: ₹{credit_account.current_balance}."})
            
            credit_account.current_balance += final_total
            credit_account.save(update_fields=['current_balance', 'updated_at'])

        order.total_amount = final_total
        order.coupon = coupon
        order.discount_amount = discount_amount
        order.save()
        
        # ==========================================================
        # GENERATE EMI PLAN & INSTALLMENTS
        # ==========================================================
        if payment_method == 'EMI':
            monthly_installment = (final_total / Decimal(emi_months)).quantize(Decimal('0.01'))
            emi_plan = EMIPlan.objects.create(
                order=order,
                buyer=user,
                total_amount=final_total,
                emi_months=emi_months,
                monthly_installment=monthly_installment
            )
            
            installments_to_create = []
            today = timezone.now().date()
            for i in range(1, emi_months + 1):
                due_date = today + timedelta(days=30 * i)
                installments_to_create.append(
                    EMIInstallment(
                        emi_plan=emi_plan,
                        installment_number=i,
                        due_date=due_date,
                        amount_due=monthly_installment
                    )
                )
            EMIInstallment.objects.bulk_create(installments_to_create)

        cart.items.all().delete()  # Clear cart upon success

        response_data = OrderSerializer(order).data
        
        # Dynamic UPI Deep Linking implementation (NPCI spec compliant)
        if payment_method == 'UPI':
            import urllib.parse
            pa = settings.UPI_PAYEE_VPA
            pn = urllib.parse.quote(settings.UPI_PAYEE_NAME)
            am = f"{final_total:.2f}"
            tr = str(order.id)
            tn = urllib.parse.quote(f"Payment for Order {order.id} on {settings.UPI_PAYEE_NAME}")
            response_data['upi_deep_link'] = f"upi://pay?pa={pa}&pn={pn}&am={am}&tr={tr}&cu=INR&tn={tn}"
            
        return Response(response_data, status=status.HTTP_201_CREATED)


# ============================================================================
# ORDER VIEWSET
# ============================================================================

class OrderViewSet(mixins.UpdateModelMixin, viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for managing orders.
    - Buyers can view their own orders.
    - Shopkeepers can view orders containing their products.
    - Only shopkeepers or admins can update order status and payment_status.
    """
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'payment_status', 'payment_method']
    search_fields = ['id', 'transaction_id']
    ordering_fields = ['created_at', 'total_amount']
    ordering = ['-created_at']

    def get_queryset(self):
        """
        Filter orders based on user role.
        """
        user = self.request.user
        
        if getattr(user, 'is_admin_user', False):
            return Order.objects.all()
            
        elif user.is_shopkeeper:
            try:
                # Distinct is used because multiple items in an order might belong to the same shop
                return Order.objects.filter(items__product__shop=user.shop_profile).distinct()
            except ShopProfile.DoesNotExist:
                return Order.objects.none()
                
        # Default to Buyer: show only their own orders
        return Order.objects.filter(user=user)

    def get_serializer_class(self):
        if self.action in ['update', 'partial_update']:
            return OrderUpdateSerializer
        return OrderSerializer

    def perform_update(self, serializer):
        user = self.request.user
        if not (user.is_shopkeeper or getattr(user, 'is_admin_user', False)):
            raise PermissionDenied({"detail": "Only shopkeepers or admins can update orders."})
        serializer.save()


# ============================================================================
# DELIVERY ORDER VIEWSET
# ============================================================================

class DeliveryOrderViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for Delivery Boys to manage their deliveries.
    - View confirmed orders (ready for pickup) or their own assigned orders.
    - Accept an order (assign to self).
    - Complete delivery.
    """
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsDeliveryBoyRole]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'payment_status', 'payment_method']
    search_fields = ['id', 'user__full_name', 'user__phone_number']
    ordering_fields = ['created_at', 'total_amount']
    ordering = ['created_at']  # Oldest first for delivery

    def get_queryset(self):
        """
        Delivery boys can see orders that are CONFIRMED and unassigned, 
        OR orders that are already assigned to them.
        """
        user = self.request.user
        try:
            delivery_profile = user.delivery_profile
            return Order.objects.filter(
                Q(status='CONFIRMED', delivery_boy__isnull=True) | 
                Q(delivery_boy=delivery_profile)
            ).distinct()
        except DeliveryProfile.DoesNotExist:
            return Order.objects.none()

    @action(detail=True, methods=['patch'])
    def accept_order(self, request, pk=None):
        """Accept an order to deliver."""
        order = self.get_object()
        
        try:
            delivery_profile = request.user.delivery_profile
        except DeliveryProfile.DoesNotExist:
            raise PermissionDenied({"detail": "Delivery profile not found. Please setup your profile first."})

        if order.status != 'CONFIRMED':
            raise ValidationError({"detail": "Only CONFIRMED orders can be accepted."})
            
        if order.delivery_boy is not None:
            raise ValidationError({"detail": "This order has already been assigned to a delivery boy."})

        # Assign and update status
        order.delivery_boy = delivery_profile
        order.status = 'OUT_FOR_DELIVERY'
        order.save(update_fields=['delivery_boy', 'status', 'updated_at'])

        logger.info(f"Delivery boy {request.user.email} accepted order {order.id}")
        return Response(self.get_serializer(order).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['patch'])
    @transaction.atomic
    def complete_delivery(self, request, pk=None):
        """Mark an order as delivered."""
        order = self.get_object()
        
        try:
            delivery_profile = request.user.delivery_profile
        except DeliveryProfile.DoesNotExist:
            raise PermissionDenied({"detail": "Delivery profile not found."})

        if order.delivery_boy != delivery_profile:
            raise PermissionDenied({"detail": "You are not assigned to this order."})
            
        if order.status != 'OUT_FOR_DELIVERY':
            raise ValidationError({"detail": "Order must be OUT_FOR_DELIVERY to be marked as delivered."})

        # Complete delivery
        order.status = 'DELIVERED'
        order.save(update_fields=['status', 'updated_at'])
        
        # Update delivery boy stats
        delivery_profile.total_deliveries += 1
        delivery_profile.save(update_fields=['total_deliveries', 'updated_at'])

        # ==========================================================
        # WALLET SPLIT LOGIC
        # ==========================================================
        total = order.total_amount

        # 1. Shopkeeper Split (92%) to Escrow (pending_balance)
        shopkeeper_amount = (total * Decimal('0.92')).quantize(Decimal('0.01'))
        first_item = order.items.first()
        if first_item and first_item.product and first_item.product.shop:
            shopkeeper_user = first_item.product.shop.user
            shopkeeper_wallet, _ = UserWallet.objects.get_or_create(user=shopkeeper_user)
            shopkeeper_wallet.pending_balance += shopkeeper_amount
            shopkeeper_wallet.save(update_fields=['pending_balance'])
            WalletTransaction.objects.create(
                wallet=shopkeeper_wallet,
                amount=shopkeeper_amount,
                transaction_type='CREDIT',
                status='PENDING',
                description=f"Order Revenue (Order #{order.id})",
                reference_order=order
            )

        # 2. Delivery Boy Split (3%) to Escrow (pending_balance)
        delivery_amount = (total * Decimal('0.03')).quantize(Decimal('0.01'))
        delivery_user = order.delivery_boy.user
        delivery_wallet, _ = UserWallet.objects.get_or_create(user=delivery_user)
        delivery_wallet.pending_balance += delivery_amount
        delivery_wallet.save(update_fields=['pending_balance'])
        WalletTransaction.objects.create(
            wallet=delivery_wallet,
            amount=delivery_amount,
            transaction_type='CREDIT',
            status='PENDING',
            description=f"Delivery Fee (Order #{order.id})",
            reference_order=order
        )

        # 3. Platform Revenue (5%) credited directly
        platform_amount = total - shopkeeper_amount - delivery_amount
        admin_users = CustomUser.objects.filter(role='ADMIN', is_active=True)
        if admin_users.exists():
            admin_wallet, _ = UserWallet.objects.get_or_create(user=admin_users.first())
            admin_wallet.add_balance(platform_amount, description=f"Platform Commission (Order #{order.id})")
            WalletTransaction.objects.create(
                wallet=admin_wallet,
                amount=platform_amount,
                transaction_type='CREDIT',
                status='COMPLETED',
                description=f"Platform Commission (Order #{order.id})",
                reference_order=order
            )
            
        # Simulated scheduled task to release pending balances after return window expires
        # e.g., clear_escrow_balances.apply_async(args=[order.id], countdown=86400)

        logger.info(f"Delivery boy {request.user.email} completed order {order.id}")
        return Response(self.get_serializer(order).data, status=status.HTTP_200_OK)


# ============================================================================
# KYC VIEWSET
# ============================================================================

class KYCViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing KYC documents.
    - Standard users can view and edit their own KYC.
    - Admins can view all and approve/reject KYCs.
    """
    permission_classes = [IsAuthenticated]
    serializer_class = KYCDocumentSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['verification_status']
    search_fields = ['user__full_name', 'user__phone_number', 'pan_number', 'aadhaar_number']
    ordering_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']

    def get_queryset(self):
        user = self.request.user
        if getattr(user, 'is_admin_user', False):
            return KYCDocument.objects.all()
        return KYCDocument.objects.filter(user=user)

    def perform_create(self, serializer):
        if KYCDocument.objects.filter(user=self.request.user).exists():
            raise ValidationError({"detail": "KYC document already exists for this user."})
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['patch'], permission_classes=[IsAuthenticated, IsAdminRole])
    def approve_reject_kyc(self, request, pk=None):
        kyc = self.get_object()
        status_val = request.data.get('verification_status')
        remarks = request.data.get('admin_remarks', '')

        if status_val not in ['APPROVED', 'REJECTED']:
            raise ValidationError({"verification_status": "Status must be either 'APPROVED' or 'REJECTED'."})

        kyc.verification_status = status_val
        kyc.admin_remarks = remarks
        kyc.save(update_fields=['verification_status', 'admin_remarks', 'updated_at'])

        logger.info(f"Admin {request.user.email} marked KYC {kyc.id} as {status_val}")
        return Response(self.get_serializer(kyc).data, status=status.HTTP_200_OK)


# ============================================================================
# COUPON VIEWSET
# ============================================================================

class CouponViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing coupons.
    Only Admins can perform CRUD operations.
    """
    permission_classes = [IsAuthenticated, IsAdminRole]
    serializer_class = CouponSerializer
    queryset = Coupon.objects.all()
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['active', 'discount_type']
    search_fields = ['code']
    ordering_fields = ['created_at', 'valid_to']
    ordering = ['-created_at']


# ============================================================================
# NOTIFICATION VIEWSET
# ============================================================================

class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for managing notifications.
    - Users can view their own notifications.
    - Users can mark notifications as read.
    - Admins can broadcast notifications to all or specific roles.
    """
    permission_classes = [IsAuthenticated]
    serializer_class = NotificationSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['notification_type', 'priority', 'is_read']
    search_fields = ['title', 'message']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)

    @action(detail=True, methods=['patch'])
    def mark_read(self, request, pk=None):
        """Mark a specific notification as read."""
        notification = self.get_object()
        if not notification.is_read:
            notification.is_read = True
            notification.save(update_fields=['is_read'])
        return Response(self.get_serializer(notification).data, status=status.HTTP_200_OK)

    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        """Mark all unread notifications of the user as read."""
        updated_count = Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
        return Response({"detail": f"{updated_count} notifications marked as read."}, status=status.HTTP_200_OK)

    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated, IsAdminRole])
    def broadcast(self, request):
        """Broadcast a notification to all users or a specific role."""
        title = request.data.get('title')
        message = request.data.get('message')
        target_role = request.data.get('target_role')

        if not title or not message:
            raise ValidationError({"detail": "Title and message are required."})

        users = CustomUser.objects.filter(is_active=True)
        if target_role:
            users = users.filter(role=target_role)

        notifications = [Notification(user=user, title=title, message=message, notification_type='BROADCAST', priority=request.data.get('priority', 'NORMAL')) for user in users]
        Notification.objects.bulk_create(notifications)

        logger.info(f"Admin {request.user.email} broadcasted message to {len(notifications)} users.")
        return Response({"detail": f"Broadcast sent to {len(notifications)} users successfully."}, status=status.HTTP_201_CREATED)


# ============================================================================
# SUPPORT TICKET VIEWSET
# ============================================================================

class SupportTicketViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing support tickets and chat messages.
    - Users can view and create their own tickets.
    - Admins can view and manage all tickets.
    - Both can reply to tickets.
    """
    permission_classes = [IsAuthenticated]
    serializer_class = SupportTicketSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status']
    search_fields = ['subject', 'user__full_name', 'user__email']
    ordering_fields = ['created_at', 'updated_at']
    ordering = ['-updated_at']

    def get_queryset(self):
        user = self.request.user
        if getattr(user, 'is_admin_user', False):
            return SupportTicket.objects.all()
        return SupportTicket.objects.filter(user=user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'])
    def reply(self, request, pk=None):
        """Add a new chat message to a ticket."""
        ticket = self.get_object()
        message_text = request.data.get('message')
        
        if not message_text:
            raise ValidationError({"message": "Message content is required."})

        ChatMessage.objects.create(
            ticket=ticket,
            sender=request.user,
            message=message_text
        )

        ticket.updated_at = timezone.now()
        ticket.save(update_fields=['updated_at'])

        return Response(self.get_serializer(ticket).data, status=status.HTTP_201_CREATED)


# ============================================================================
# EMI VIEWSET
# ============================================================================

class EMIViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for users to view and pay their active EMI installments.
    """
    permission_classes = [IsAuthenticated]
    serializer_class = EMIPlanSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def get_queryset(self):
        return EMIPlan.objects.filter(buyer=self.request.user)

    @action(detail=True, methods=['post'])
    def pay_installment(self, request, pk=None):
        """Pay a specific EMI installment."""
        emi_plan = self.get_object()
        installment_id = request.data.get('installment_id')
        
        if not installment_id:
            raise ValidationError({"installment_id": "installment_id is required."})
            
        try:
            installment = EMIInstallment.objects.get(id=installment_id, emi_plan=emi_plan)
        except EMIInstallment.DoesNotExist:
            raise ValidationError({"installment_id": "Invalid installment."})
            
        if installment.status == 'PAID':
            raise ValidationError({"detail": "This installment is already paid."})
            
        installment.status = 'PAID'
        installment.paid_on = timezone.now()
        installment.save(update_fields=['status', 'paid_on'])

        # Complete plan if no pending installments remain
        if not emi_plan.installments.filter(status__in=['PENDING', 'OVERDUE']).exists():
            emi_plan.status = 'COMPLETED'
            emi_plan.save(update_fields=['status'])

        return Response(self.get_serializer(emi_plan).data, status=status.HTTP_200_OK)


# ============================================================================
# IOT & WEATHER VIEWSETS
# ============================================================================

class IoTNodeViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing IoT Nodes.
    Restricted to Admins.
    """
    permission_classes = [IsAuthenticated, IsAdminRole]
    serializer_class = IoTNodeSerializer
    queryset = IoTNode.objects.all()
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['is_active']
    search_fields = ['device_id', 'location_name']
    ordering_fields = ['last_active']
    ordering = ['-last_active']


class WeatherDataViewSet(viewsets.ModelViewSet):
    """
    ViewSet for IoT Weather Data.
    Allows POST without authentication for hardware devices.
    Requires authentication for reading data.
    """
    serializer_class = WeatherDataSerializer
    queryset = WeatherData.objects.all()
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['node']
    ordering_fields = ['timestamp', 'temperature']
    ordering = ['-timestamp']

    def get_permissions(self):
        if self.request.method == 'POST':
            return [AllowAny()]
        return [IsAuthenticated()]


class FarmerReportViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing Farmer Reports.
    """
    serializer_class = FarmerReportSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['crop_name']
    search_fields = ['crop_name', 'issue_description', 'farmer__full_name']
    ordering_fields = ['reported_at']
    ordering = ['-reported_at']

    def get_queryset(self):
        if getattr(self.request.user, 'is_admin_user', False):
            return FarmerReport.objects.all()
        return FarmerReport.objects.filter(farmer=self.request.user)

    def perform_create(self, serializer):
        serializer.save(farmer=self.request.user)


# ============================================================================
# VIDEO & MEDIA VIEWSETS
# ============================================================================

class VideoCategoryViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing Video Categories.
    """
    queryset = VideoCategory.objects.all()
    serializer_class = VideoCategorySerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [IsAuthenticated()]
        return [IsAuthenticated(), IsAdminRole()]


class VideoViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing Videos.
    """
    queryset = Video.objects.all()
    serializer_class = VideoSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['category', 'target_audience', 'is_featured']
    search_fields = ['title', 'description']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def get_permissions(self):
        if self.action in ['list', 'retrieve', 'featured_videos']:
            return [IsAuthenticated()]
        return [IsAuthenticated(), IsAdminRole()]

    @action(detail=False, methods=['get'])
    def featured_videos(self, request):
        """Return only featured videos."""
        videos = self.get_queryset().filter(is_featured=True)
        serializer = self.get_serializer(videos, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


# ============================================================================
# GIS MAP SYSTEM VIEWSETS
# ============================================================================

class MapConfigurationViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Map Configuration (Singleton).
    """
    serializer_class = MapConfigurationSerializer
    queryset = MapConfiguration.objects.all()

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [IsAuthenticated()]
        return [IsAuthenticated(), IsAdminRole()]

    def list(self, request):
        # Always guarantee the singleton object is returned for the frontend
        config, _ = MapConfiguration.objects.get_or_create(id=1)
        serializer = self.get_serializer(config)
        return Response(serializer.data, status=status.HTTP_200_OK)


class MapLandmarkViewSet(viewsets.ModelViewSet):
    """
    ViewSet for custom Map Landmarks.
    """
    serializer_class = MapLandmarkSerializer
    queryset = MapLandmark.objects.all()

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [IsAuthenticated()]
        return [IsAuthenticated(), IsAdminRole()]


class MapZoneViewSet(viewsets.ModelViewSet):
    """
    ViewSet for polygonal Map Zones.
    """
    serializer_class = MapZoneSerializer
    queryset = MapZone.objects.all()

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [IsAuthenticated()]
        return [IsAuthenticated(), IsAdminRole()]


# Real-Time Redis Pub/Sub Helper
def publish_location_telemetry(order_id, delivery_boy_id, lat, lng, timestamp):
    try:
        import redis, json
        from django.conf import settings
        # This assumes REDIS_URL is configured in settings.py for this specific pub/sub feature
        # or that the default cache is the correct Redis instance.
        redis_url = getattr(settings, 'REDIS_URL', 'redis://localhost:6379/0')
        r = redis.from_url(redis_url)
        payload = json.dumps({"order_id": order_id, "delivery_boy_id": delivery_boy_id, "lat": lat, "lng": lng, "timestamp": timestamp})
        r.publish(f"delivery_tracking_{order_id}", payload)
    except Exception as e:
        import logging
        logging.getLogger(__name__).error(f"Redis telemetry publish failed: {e}")

class DeliveryTrackingViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Live Delivery Tracking.
    """
    serializer_class = DeliveryTrackingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if getattr(user, 'is_admin_user', False):
            return DeliveryTracking.objects.all()
        elif user.is_delivery_boy:
            return DeliveryTracking.objects.filter(delivery_boy=user)
        return DeliveryTracking.objects.filter(order__user=user)

    @action(detail=True, methods=['patch'])
    def update_location(self, request, pk=None):
        tracking = self.get_object()
        if tracking.delivery_boy != request.user:
            raise PermissionDenied({"detail": "Only the assigned delivery boy can update tracking for this order."})
        
        # Using partial update with serializer checks validation strictly
        serializer = self.get_serializer(tracking, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        # Publish live telemetry stream directly to Redis
        publish_location_telemetry(
            order_id=tracking.order.id,
            delivery_boy_id=tracking.delivery_boy.id,
            lat=float(tracking.current_latitude),
            lng=float(tracking.current_longitude),
            timestamp=tracking.last_updated.isoformat()
        )
        
        return Response(serializer.data, status=status.HTTP_200_OK)


# ============================================================================
# ADMIN REGISTRATION VIEWSET
# ============================================================================

class AdminApplicationViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Admin Applications.
    """
    permission_classes = [IsAuthenticated]
    serializer_class = AdminApplicationSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status']
    search_fields = ['applicant__full_name', 'applicant__email']
    ordering_fields = ['applied_on', 'test_score', 'interview_date']
    ordering = ['-applied_on']

    def get_queryset(self):
        user = self.request.user
        if getattr(user, 'is_admin_user', False):
            return AdminApplication.objects.all()
        return AdminApplication.objects.filter(applicant=user)

    def perform_create(self, serializer):
        if AdminApplication.objects.filter(applicant=self.request.user, status__in=['APPLIED', 'TEST_PASSED', 'INTERVIEW_SCHEDULED']).exists():
            raise ValidationError({"detail": "You already have an active admin application."})
        serializer.save(applicant=self.request.user)

    @action(detail=True, methods=['patch'], permission_classes=[IsAuthenticated, IsAdminRole])
    def update_status(self, request, pk=None):
        application = self.get_object()
        
        if 'status' in request.data:
            application.status = request.data['status']
        if 'test_score' in request.data:
            application.test_score = request.data['test_score']
        if 'interview_date' in request.data:
            application.interview_date = request.data['interview_date']
        if 'admin_remarks' in request.data:
            application.admin_remarks = request.data['admin_remarks']
            
        application.save()

        if application.status == 'APPROVED':
            application.applicant.role = 'ADMIN'
            application.applicant.is_staff = True
            application.applicant.is_superuser = True
            application.applicant.save(update_fields=['role', 'is_staff', 'is_superuser'])

        return Response(self.get_serializer(application).data, status=status.HTTP_200_OK)
