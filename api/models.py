# pyrefly: ignore [missing-import]
from .managers import CustomUserManager
# pyrefly: ignore [missing-import]
from django.db import models
# pyrefly: ignore [missing-import]
from django.contrib.auth.models import AbstractUser
# Create your models here.

class CustomUser(AbstractUser):
    username = models.CharField(max_length=255,unique=True,primary_key=True)
    email = models.EmailField(unique=True)
    is_active =  models.BooleanField(default=True)
    is_staff = models.BooleanField(default = False)

    objects = CustomUserManager()

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['email']

    def __str__(self):
        return self.username

class Movie(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    genre = models.CharField(max_length=100)


    def __str__(self):
        return self.title

class Comments(models.Model):
    movie = models.ForeignKey(Movie,on_delete=models.CASCADE,related_name='comments')
    user = models.ForeignKey(CustomUser,on_delete=models.DO_NOTHING,related_name='comments')
    text = models.TextField()

    def __str__(self):
        return f"A comment by {self.user.username}"
