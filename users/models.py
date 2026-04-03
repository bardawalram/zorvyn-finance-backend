from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


# roles that exist in the system
ROLE_VIEWER = 'viewer'
ROLE_ANALYST = 'analyst'
ROLE_ADMIN = 'admin'

ROLE_CHOICES = [
    (ROLE_VIEWER, 'Viewer'),
    (ROLE_ANALYST, 'Analyst'),
    (ROLE_ADMIN, 'Admin'),
]

STATUS_ACTIVE = 'active'
STATUS_INACTIVE = 'inactive'

STATUS_CHOICES = [
    (STATUS_ACTIVE, 'Active'),
    (STATUS_INACTIVE, 'Inactive'),
]


class UserManager(BaseUserManager):
    def create_user(self, email, name, password=None, role=ROLE_VIEWER):
        if not email:
            raise ValueError('Email is required')
        email = self.normalize_email(email)
        user = self.model(email=email, name=name, role=role)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, name, password=None):
        user = self.create_user(email, name, password, role=ROLE_ADMIN)
        user.is_staff = True
        user.is_superuser = True
        user.save(using=self._db)
        return user


class User(AbstractBaseUser, PermissionsMixin):
    name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_VIEWER)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_ACTIVE)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name']

    def __str__(self):
        return f"{self.name} ({self.email})"

    # helper methods to check role easily
    def is_admin(self):
        return self.role == ROLE_ADMIN

    def is_analyst(self):
        return self.role == ROLE_ANALYST

    def is_viewer(self):
        return self.role == ROLE_VIEWER
