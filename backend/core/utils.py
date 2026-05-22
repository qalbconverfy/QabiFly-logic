import os
import random
import requests
from django.conf import settings
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
import logging

logger = logging.getLogger(__name__)


# ============================================================================
# OTP - CORE UTILITIES
# ============================================================================

def generate_otp(length=6):
    """
    Generate a random OTP of specified length.
    """
    otp = ''.join([str(random.randint(0, 9)) for _ in range(length)])
    return otp


def save_otp(key_type, identifier, otp, expiry_seconds=300):
    """
    Save OTP to cache with expiry and track attempts.
    """
    try:
        cache_key = f"otp:{key_type}:{identifier}"
        cache.set(cache_key, otp, expiry_seconds)
        
        attempt_key = f"otp_attempts:{key_type}:{identifier}"
        attempts = cache.get(attempt_key, 0)
        cache.set(attempt_key, attempts + 1, expiry_seconds)
        
        logger.info(f"OTP for {key_type}:{identifier} saved to cache.")
        return True
    except Exception as e:
        logger.error(f"Error saving OTP to cache for {key_type}:{identifier}: {str(e)}")
        return False


def get_otp(key_type, identifier):
    """
    Retrieve OTP from cache.
    """
    try:
        cache_key = f"otp:{key_type}:{identifier}"
        otp = cache.get(cache_key)
        return otp
    except Exception as e:
        logger.error(f"Error retrieving OTP from cache for {key_type}:{identifier}: {str(e)}")
        return None


def delete_otp(key_type, identifier):
    """
    Delete OTP and attempt counter from cache.
    """
    try:
        cache.delete(f"otp:{key_type}:{identifier}")
        cache.delete(f"otp_attempts:{key_type}:{identifier}")
        logger.info(f"OTP for {key_type}:{identifier} deleted from cache.")
        return True
    except Exception as e:
        logger.error(f"Error deleting OTP from cache for {key_type}:{identifier}: {str(e)}")
        return False


def get_otp_attempts(key_type, identifier):
    """
    Get number of OTP requests for a given identifier.
    """
    attempt_key = f"otp_attempts:{key_type}:{identifier}"
    return cache.get(attempt_key, 0)


# ============================================================================
# EMAIL OTP (PRIMARY AUTH METHOD)
# ============================================================================

def send_otp_email(email, otp):
    """
    Send OTP to user's email using Django's send_mail.
    """
    try:
        subject = 'QabiFly - Your OTP Code'
        
        message = f"""
Hello,

Your OTP (One-Time Password) for QabiFly is:

    {otp}

This code will expire in 5 minutes. Please do not share this code with anyone.

If you did not request this code, please ignore this email.

Best regards,
QabiFly Team
"""
        
        html_message = f"""
<html>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
    <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
        <h2 style="color: #2c3e50;">QabiFly - Your OTP Code</h2>
        <p>Hello,</p>
        <p>Your OTP (One-Time Password) for QabiFly is:</p>
        <div style="background-color: #f8f9fa; padding: 20px; border-radius: 8px; text-align: center; margin: 20px 0;">
            <p style="font-size: 32px; font-weight: bold; letter-spacing: 2px; margin: 0; color: #27ae60;">{otp}</p>
        </div>
        <p><strong>This code will expire in 5 minutes.</strong></p>
        <p style="color: #e74c3c; font-weight: bold;">Please do not share this code with anyone.</p>
        <p>If you did not request this code, please ignore this email.</p>
        <hr style="border: none; border-top: 1px solid #ddd; margin: 20px 0;">
        <p style="font-size: 12px; color: #7f8c8d;">
            Best regards,<br>
            QabiFly Team
        </p>
    </div>
</body>
</html>
"""
        
        # Send email
        sent = send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            html_message=html_message,
            fail_silently=False,
        )
        
        if sent:
            logger.info(f"OTP email sent successfully to {email}")
            return {
                'success': True,
                'message': 'OTP sent to your email',
            }
        else:
            logger.warning(f"Failed to send OTP email to {email}")
            return {
                'success': False,
                'message': 'Failed to send OTP email. Please try again.',
            }
    
    except Exception as e:
        logger.error(f"Error sending OTP email to {email}: {str(e)}")
        return {
            'success': False,
            'message': 'An unexpected error occurred. Please try again.',
        }


def send_email_otp_complete(email, otp=None):
    """
    Complete OTP generation and email sending workflow.
    
    Args:
        email: User's email address
        otp: Optional OTP to send (if not provided, will generate)
    
    Returns:
        dict: Response containing success status and message
    """
    try:
        # Generate OTP if not provided
        if otp is None:
            otp = generate_otp()
        
        # Save OTP to Redis (5 minutes expiry)
        cache_saved = save_otp('email', email, otp, expiry_seconds=300)
        
        if not cache_saved:
            return {
                'success': False,
                'message': 'Failed to process OTP. Please try again.',
            }
        
        # Send OTP via email
        email_response = send_otp_email(email, otp)
        
        if email_response['success']:
            return {
                'success': True,
                'message': 'OTP sent to your email',
                'otp': otp if settings.DEBUG else None,  # Return OTP only in debug mode
            }
        else:
            # Delete OTP from cache if email sending failed
            delete_otp('email', email)
            return {
                'success': False,
                'message': email_response['message'],
            }
    
    except ValidationError as e:
        return {
            'success': False,
            'message': str(e),
        }
    
    except Exception as e:
        logger.error(f"Error in send_email_otp_complete: {str(e)}")
        return {
            'success': False,
            'message': 'An error occurred while sending OTP. Please try again.',
            'otp': None,
        }


def verify_email_otp(email, provided_otp):
    """
    Verify OTP provided by user against stored OTP in cache.
    
    Args:
        email: User's email address
        provided_otp: OTP provided by user
    
    Returns:
        dict: Response containing success status and message
    """
    try:
        # Get stored OTP from Redis
        stored_otp = get_otp('email', email)
        
        if stored_otp is None:
            return {
                'success': False,
                'message': 'OTP expired. Please request a new OTP.',
            }
        
        # Compare OTPs
        if str(provided_otp).strip() == str(stored_otp).strip():
            # OTP is correct, delete it from cache
            delete_otp('email', email)
            logger.info(f"Email OTP verified successfully for {email}")
            return {
                'success': True,
                'message': 'OTP verified successfully',
            }
        else:
            return {
                'success': False,
                'message': 'Invalid OTP. Please try again.',
            }
    
    except Exception as e:
        logger.error(f"Error verifying email OTP: {str(e)}")
        return {
            'success': False,
            'message': 'An error occurred during OTP verification. Please try again.',
        }


def check_otp_rate_limit(key_type, identifier, max_attempts=5, period_minutes=5):
    """
    Check if an identifier has exceeded OTP request rate limit.
    
    Args:
        key_type: 'email' or 'phone'
        identifier: The email address or phone number
        max_attempts: Maximum allowed attempts (default: 5)
        period_minutes: Time window in minutes (default: 5)
    
    Returns:
        dict: Response containing rate_limited status and message
    """
    attempts = get_otp_attempts(key_type, identifier)
    
    if attempts >= max_attempts:
        message = f'Too many OTP requests. Please try again after {period_minutes} minutes.'
        return {'rate_limited': True, 'message': message, 'remaining_attempts': 0}
    
    return {
        'rate_limited': False,
        'message': 'OK',
        'remaining_attempts': max_attempts - attempts,
    }


# ============================================================================
# PHONE VERIFICATION (SECONDARY - AFTER EMAIL AUTH)
# ============================================================================

def send_phone_otp_fast2sms(phone_number, otp):
    """
    Send OTP via Fast2SMS API. For production use.
    
    Args:
        phone_number: Recipient's phone number (with country code)
        otp: 6-digit OTP to send
    
    Returns:
        dict: Response containing success status and message
    
    Raises:
        ValidationError: If API key is not configured
    """
    api_key = getattr(settings, 'FAST2SMS_API_KEY', None)
    if not api_key:
        logger.error("FAST2SMS_API_KEY not configured in settings")
        raise ValidationError("SMS service not configured. Please contact support.")
    
    try:
        url = "https://www.fast2sms.com/dev/bulkV2"
        message = f"Your QabiFly OTP is: {otp}. Valid for 5 minutes. Do not share this OTP."
        headers = {'authorization': api_key, 'Content-Type': 'application/json'}
        payload = {'route': 'otp', 'numbers': phone_number, 'message': message}
        
        response = requests.post(url, json=payload, headers=headers, timeout=10)
        response.raise_for_status()
        response_data = response.json()
        
        if response_data.get('return') is True:
            logger.info(f"OTP sent successfully to {phone_number} via Fast2SMS")
            return {'success': True, 'message': 'OTP sent successfully', 'request_id': response_data.get('request_id')}
        else:
            error_message = response_data.get('message', 'Unknown error from Fast2SMS')
            logger.warning(f"Fast2SMS API error for {phone_number}: {error_message}")
            return {'success': False, 'message': error_message}
            
    except requests.exceptions.RequestException as e:
        logger.error(f"Fast2SMS API request error for {phone_number}: {str(e)}")
        return {'success': False, 'message': 'Failed to send OTP. Please try again.'}
    except Exception as e:
        logger.error(f"Unexpected error sending OTP via Fast2SMS: {str(e)}")
        return {'success': False, 'message': 'An unexpected error occurred.'}


def send_phone_otp_console(phone_number, otp):
    """
    Simulate phone OTP by printing to console/logs.
    Used for development and testing.
    
    Args:
        phone_number: Recipient's phone number
        otp: 6-digit OTP to send
    
    Returns:
        dict: Response containing success status and message
    """
    try:
        # Print to console for development
        message = f"\n{'='*60}\n📱 PHONE OTP (Development Only)\n{'='*60}\nPhone: {phone_number}\nOTP: {otp}\n{'='*60}\n"
        print(message)
        logger.warning(f"Phone OTP for {phone_number}: {otp}")
        
        return {
            'success': True,
            'message': 'OTP sent to phone (simulated)',
        }
    
    except Exception as e:
        logger.error(f"Error sending phone OTP: {str(e)}")
        return {
            'success': False,
            'message': 'Failed to send OTP to phone.',
        }


def send_phone_otp_complete(phone_number, otp=None, use_sms_api=False):
    """
    Complete OTP generation and phone OTP workflow.
    
    Args:
        phone_number: User's phone number
        otp: Optional OTP to send (if not provided, will generate)
    
    Returns:
        dict: Response containing success status and message
    """
    try:
        # Generate OTP if not provided
        if otp is None:
            otp = generate_otp()
        
        # Save OTP to cache (5 minutes expiry)
        cache_saved = save_otp('phone', phone_number, otp, expiry_seconds=300)
        
        if not cache_saved:
            return {
                'success': False,
                'message': 'Failed to process OTP. Please try again.',
            }
        
        # Send OTP via SMS API (production) or console (development)
        if use_sms_api and not settings.DEBUG:
            otp_response = send_phone_otp_fast2sms(phone_number, otp)
        else:
            otp_response = send_phone_otp_console(phone_number, otp)
        
        if otp_response['success']:
            return {
                'success': True,
                'message': 'OTP sent to your phone',
                'otp': otp if settings.DEBUG else None,
            }
        else:
            delete_otp('phone', phone_number)
            return {
                'success': False,
                'message': otp_response['message'],
            }
    
    except Exception as e:
        logger.error(f"Error in send_phone_otp_complete: {str(e)}")
        return {
            'success': False,
            'message': 'An error occurred while sending OTP. Please try again.',
        }


def verify_phone_otp(phone_number, provided_otp):
    """
    Verify OTP provided by user for phone number.
    
    Args:
        phone_number: User's phone number
        provided_otp: OTP provided by user
    
    Returns:
        dict: Response containing success status and message
    """
    try:
        stored_otp = get_otp('phone', phone_number)
        
        if stored_otp is None:
            return {
                'success': False,
                'message': 'OTP expired. Please request a new OTP.',
            }
        
        if str(provided_otp).strip() == str(stored_otp).strip():
            delete_otp('phone', phone_number)
            logger.info(f"Phone OTP verified successfully for {phone_number}")
            return {
                'success': True,
                'message': 'Phone number verified successfully',
            }
        else:
            return {
                'success': False,
                'message': 'Invalid OTP. Please try again.',
            }
    
    except Exception as e:
        logger.error(f"Error verifying phone OTP: {str(e)}")
        return {
            'success': False,
            'message': 'An error occurred during OTP verification. Please try again.',
        }
