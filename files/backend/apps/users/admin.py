"""Users admin configuration."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Company, UserProfile, Address


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['email', 'username', 'first_name', 'last_name', 'role', 'is_active', 'created_at']
    list_filter = ['role', 'is_active', 'is_staff', 'created_at']
    search_fields = ['email', 'username', 'first_name', 'last_name', 'phone']
    ordering = ['-created_at']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Дополнительная информация', {
            'fields': ('role', 'phone', 'avatar', 'bio', 'birth_date', 'company', 'position',
                      'email_notifications', 'sms_notifications', 'push_notifications',
                      'two_factor_enabled', 'last_login_ip')
        }),
    )
    
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Дополнительная информация', {
            'fields': ('role', 'phone', 'first_name', 'last_name')
        }),
    )


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ['name', 'inn', 'kpp', 'email', 'phone', 'is_active', 'created_at']
    list_filter = ['is_active', 'is_sme', 'vat_registered', 'created_at']
    search_fields = ['name', 'inn', 'kpp', 'email']
    ordering = ['name']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'short_name', 'inn', 'kpp', 'ogrn')
        }),
        ('Адреса', {
            'fields': ('legal_address', 'actual_address')
        }),
        ('Контакты', {
            'fields': ('email', 'phone', 'website')
        }),
        ('Документы', {
            'fields': ('charter_file', 'ogrn_certificate')
        }),
        ('Статус', {
            'fields': ('is_sme', 'vat_registered', 'personal_price_coefficient', 'is_active')
        }),
    )


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'city', 'preferred_contact_method', 'total_orders', 'total_spent']
    list_filter = ['preferred_contact_method', 'city']
    search_fields = ['user__email', 'user__first_name', 'user__last_name', 'city']
    raw_id_fields = ['user']


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ['user', 'address_type', 'city', 'street', 'building', 'is_default']
    list_filter = ['address_type', 'is_default', 'country']
    search_fields = ['user__email', 'city', 'street']
    raw_id_fields = ['user']
