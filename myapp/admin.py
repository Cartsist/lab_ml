# myapp/admin.py
from django.contrib import admin
from .models import UserToken

@admin.register(UserToken)
class TwoGisTokenAdmin(admin.ModelAdmin):
    list_display = ('user', 'name', 'created_at')
    fields = ('name',)  # показываем только name

    def save_model(self, request, obj, form, change):
        # если объект новый, присваиваем текущего пользователя
        if not change:
            obj.user = request.user
        super().save_model(request, obj, form, change)