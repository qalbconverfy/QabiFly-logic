from django.contrib.auth.models import BaseUserManager


class CustomUserManager(BaseUserManager):
    """
    Custom user manager for CustomUser model.
    Uses email instead of username for authentication.
    """

    def create_user(self, email, password=None, **extra_fields):
        """
        Create and save a regular user with email.
        
        Args:
            email: User's email (unique identifier)
            password: User's password
            **extra_fields: Additional user fields
        
        Returns:
            CustomUser instance
        """
        if not email:
            raise ValueError('Email is required for user registration')
        
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        """
        Create and save a superuser with email.
        
        Args:
            email: Superuser's email
            password: Superuser's password
            **extra_fields: Additional user fields
        
        Returns:
            CustomUser instance (superuser)
        """
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'ADMIN')
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True')
        
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True')
        
        return self.create_user(email, password, **extra_fields)
