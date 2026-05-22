from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    send_otp_view,
    verify_otp_view,
    send_phone_otp_view,
    verify_phone_otp_view,
    user_dashboard_view,
    manage_shop_profile_view,
    manage_delivery_profile_view,
    health_check,
    CategoryViewSet,
    ProductViewSet,
    CartViewSet,
    CheckoutAPIView,
    OrderViewSet,
    DeliveryOrderViewSet,
    KYCViewSet,
    CouponViewSet,
    NotificationViewSet,
    SupportTicketViewSet,
    EMIViewSet,
    IoTNodeViewSet,
    WeatherDataViewSet,
    FarmerReportViewSet,
    VideoCategoryViewSet,
    VideoViewSet,
    MapConfigurationViewSet,
    MapLandmarkViewSet,
    MapZoneViewSet,
    DeliveryTrackingViewSet,
    AdminApplicationViewSet,
)

app_name = 'core'

router = DefaultRouter()
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'products', ProductViewSet, basename='product')
router.register(r'cart', CartViewSet, basename='cart')
router.register(r'orders', OrderViewSet, basename='order')
router.register(r'delivery-orders', DeliveryOrderViewSet, basename='delivery-order')
router.register(r'kyc', KYCViewSet, basename='kyc')
router.register(r'coupons', CouponViewSet, basename='coupon')
router.register(r'notifications', NotificationViewSet, basename='notification')
router.register(r'tickets', SupportTicketViewSet, basename='ticket')
router.register(r'emi', EMIViewSet, basename='emi')
router.register(r'iot-nodes', IoTNodeViewSet, basename='iot-node')
router.register(r'weather', WeatherDataViewSet, basename='weather')
router.register(r'farmer-reports', FarmerReportViewSet, basename='farmer-report')
router.register(r'video-categories', VideoCategoryViewSet, basename='video-category')
router.register(r'videos', VideoViewSet, basename='video')
router.register(r'map-config', MapConfigurationViewSet, basename='map-config')
router.register(r'map-landmarks', MapLandmarkViewSet, basename='map-landmark')
router.register(r'map-zones', MapZoneViewSet, basename='map-zone')
router.register(r'delivery-tracking', DeliveryTrackingViewSet, basename='delivery-tracking')
router.register(r'admin-applications', AdminApplicationViewSet, basename='admin-application')

urlpatterns = [
    # API routes from the router
    path('', include(router.urls)),

    # Authentication endpoints
    path('auth/send-otp/', send_otp_view, name='send-otp'),
    path('auth/verify-otp/', verify_otp_view, name='verify-otp'),
    path('auth/send-phone-otp/', send_phone_otp_view, name='send-phone-otp'),
    path('auth/verify-phone-otp/', verify_phone_otp_view, name='verify-phone-otp'),
    
    # Profile & Dashboard endpoints
    path('profile/dashboard/', user_dashboard_view, name='user-dashboard'),
    path('profile/shop/', manage_shop_profile_view, name='manage-shop-profile'),
    path('profile/delivery/', manage_delivery_profile_view, name='manage-delivery-profile'),
    
    path('health/', health_check, name='health-check'),
    
    # Checkout endpoint
    path('checkout/', CheckoutAPIView.as_view(), name='checkout'),
]