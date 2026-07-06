
# pyrefly: ignore [missing-import]
from django.contrib import admin
from .models import *
# Register your models here.

class MovieAdmin(admin.ModelAdmin):
    list_display = ('title','description','genre')
    search_fields = ('title',)
    list_filter = ('genre',)

    def __str__(self):
        return self.title

admin.site.register(Movie,MovieAdmin)

@admin.register(Comments)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('user','movie','text')

    def __str__(self):
        return self.text

@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display=('username','email','is_staff')
    search_fields = ('username','email')

    def __str__(self):
        return self.username