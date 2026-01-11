from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    TENANT = 1
    LANDLORD = 2
    ROLE_CHOICES = (
        (TENANT, 'Арендатор'),
        (LANDLORD, 'Арендодатель'),
    )
    role = models.PositiveSmallIntegerField(choices=ROLE_CHOICES, default=TENANT)
    email = models.EmailField(unique=True, blank=False)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return self.email