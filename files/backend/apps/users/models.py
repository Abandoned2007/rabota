"""
User models for ElectroShield project.
Custom user model with roles: B2C, B2B, Engineer, Manager, Admin.
"""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _
from phonenumber_field.modelfields import PhoneNumberField


class User(AbstractUser):
    """
    Custom user model with roles and extended fields.
    """
    
    class Role(models.TextChoices):
        B2C = 'b2c', _('Частный клиент')
        B2B = 'b2b', _('Корпоративный клиент')
        ENGINEER = 'engineer', _('Инженер-проектировщик')
        MANAGER = 'manager', _('Менеджер компании')
        ADMIN = 'admin', _('Администратор')
    
    # Role
    role = models.CharField(
        _('Роль'),
        max_length=20,
        choices=Role.choices,
        default=Role.B2C,
        db_index=True,
    )
    
    # Contact info
    phone = PhoneNumberField(
        _('Телефон'),
        blank=True,
        help_text=_('Номер телефона в формате +7 (XXX) XXX-XX-XX'),
    )
    email = models.EmailField(
        _('Email'),
        unique=True,
        db_index=True,
    )
    
    # Profile
    avatar = models.ImageField(
        _('Аватар'),
        upload_to='users/avatars/',
        blank=True,
        null=True,
    )
    bio = models.TextField(
        _('О себе'),
        blank=True,
        max_length=1000,
    )
    birth_date = models.DateField(
        _('Дата рождения'),
        blank=True,
        null=True,
    )
    
    # B2B specific
    company = models.ForeignKey(
        'users.Company',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='employees',
        verbose_name=_('Компания'),
    )
    position = models.CharField(
        _('Должность'),
        max_length=200,
        blank=True,
    )
    
    # Notifications
    email_notifications = models.BooleanField(
        _('Email уведомления'),
        default=True,
    )
    sms_notifications = models.BooleanField(
        _('SMS уведомления'),
        default=False,
    )
    push_notifications = models.BooleanField(
        _('Push уведомления'),
        default=True,
    )
    
    # 2FA
    two_factor_enabled = models.BooleanField(
        _('Двухфакторная аутентификация'),
        default=False,
    )
    two_factor_secret = models.CharField(
        max_length=32,
        blank=True,
    )
    
    # Timestamps
    created_at = models.DateTimeField(_('Создан'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Обновлён'), auto_now=True)
    last_login_ip = models.GenericIPAddressField(
        _('Последний IP входа'),
        blank=True,
        null=True,
    )
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']
    
    class Meta:
        verbose_name = _('Пользователь')
        verbose_name_plural = _('Пользователи')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['role', 'is_active']),
            models.Index(fields=['email']),
        ]
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.get_role_display()})"
    
    @property
    def is_b2b(self):
        return self.role == self.Role.B2B
    
    @property
    def is_engineer(self):
        return self.role == self.Role.ENGINEER
    
    @property
    def is_manager(self):
        return self.role in [self.Role.MANAGER, self.Role.ADMIN]
    
    @property
    def is_admin(self):
        return self.role == self.Role.ADMIN or self.is_superuser


class Company(models.Model):
    """
    Company model for B2B clients.
    """
    
    name = models.CharField(
        _('Название компании'),
        max_length=500,
    )
    short_name = models.CharField(
        _('Краткое название'),
        max_length=100,
        blank=True,
    )
    
    # Legal info
    inn = models.CharField(
        _('ИНН'),
        max_length=12,
        unique=True,
        db_index=True,
    )
    kpp = models.CharField(
        _('КПП'),
        max_length=9,
        blank=True,
    )
    ogrn = models.CharField(
        _('ОГРН'),
        max_length=15,
        blank=True,
    )
    
    # Legal address
    legal_address = models.TextField(
        _('Юридический адрес'),
        blank=True,
    )
    actual_address = models.TextField(
        _('Фактический адрес'),
        blank=True,
    )
    
    # Contact
    email = models.EmailField(
        _('Email компании'),
        blank=True,
    )
    phone = PhoneNumberField(
        _('Телефон компании'),
        blank=True,
    )
    website = models.URLField(
        _('Сайт компании'),
        blank=True,
    )
    
    # Documents
    charter_file = models.FileField(
        _('Устав'),
        upload_to='companies/charters/',
        blank=True,
        null=True,
    )
    ogrn_certificate = models.FileField(
        _('Свидетельство ОГРН'),
        upload_to='companies/ogrn/',
        blank=True,
        null=True,
    )
    
    # B2B specific
    is_sme = models.BooleanField(
        _('Субъект МСП'),
        default=False,
        help_text=_('Субъект малого и среднего предпринимательства'),
    )
    vat_registered = models.BooleanField(
        _('Зарегистрирован в НДС'),
        default=False,
    )
    
    # Personal pricing for B2B
    personal_price_coefficient = models.DecimalField(
        _('Коэффициент персональной цены'),
        max_digits=5,
        decimal_places=2,
        default=1.00,
        help_text=_('Множитель базовой цены для данного клиента'),
    )
    
    # Timestamps
    created_at = models.DateTimeField(_('Создана'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Обновлена'), auto_now=True)
    is_active = models.BooleanField(_('Активна'), default=True)
    
    class Meta:
        verbose_name = _('Компания')
        verbose_name_plural = _('Компании')
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} (ИНН: {self.inn})"


class UserProfile(models.Model):
    """
    Extended user profile with additional information.
    """
    
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
        verbose_name=_('Пользователь'),
    )
    
    # Address
    city = models.CharField(
        _('Город'),
        max_length=100,
        blank=True,
    )
    address = models.TextField(
        _('Адрес'),
        blank=True,
    )
    postal_code = models.CharField(
        _('Почтовый индекс'),
        max_length=10,
        blank=True,
    )
    
    # Geo location (PostGIS)
    # location = models.PointField(
    #     _('Координаты'),
    #     blank=True,
    #     null=True,
    #     help_text=_('Для расчёта зоны покрытия и времени выезда'),
    # )
    
    # Preferences
    preferred_contact_method = models.CharField(
        _('Предпочтительный способ связи'),
        max_length=20,
        choices=[
            ('phone', _('Телефон')),
            ('email', _('Email')),
            ('whatsapp', _('WhatsApp')),
            ('telegram', _('Telegram')),
        ],
        default='phone',
    )
    
    # Statistics
    total_orders = models.PositiveIntegerField(
        _('Всего заказов'),
        default=0,
    )
    total_spent = models.DecimalField(
        _('Общая сумма покупок'),
        max_digits=12,
        decimal_places=2,
        default=0,
    )
    
    # Timestamps
    created_at = models.DateTimeField(_('Создан'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Обновлён'), auto_now=True)
    
    class Meta:
        verbose_name = _('Профиль пользователя')
        verbose_name_plural = _('Профили пользователей')
    
    def __str__(self):
        return f"Профиль: {self.user.get_full_name()}"


class Address(models.Model):
    """
    User addresses (multiple addresses per user).
    """
    
    class AddressType(models.TextChoices):
        HOME = 'home', _('Дом')
        WORK = 'work', _('Работа')
        DELIVERY = 'delivery', _('Доставка')
        BILLING = 'billing', _('Юридический')
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='addresses',
        verbose_name=_('Пользователь'),
    )
    
    address_type = models.CharField(
        _('Тип адреса'),
        max_length=20,
        choices=AddressType.choices,
        default=AddressType.HOME,
    )
    
    title = models.CharField(
        _('Название'),
        max_length=100,
        blank=True,
        help_text=_('Например: "Офис", "Склад"'),
    )
    
    # Address fields
    country = models.CharField(
        _('Страна'),
        max_length=100,
        default='Россия',
    )
    region = models.CharField(
        _('Регион/Область'),
        max_length=100,
        blank=True,
    )
    city = models.CharField(
        _('Город'),
        max_length=100,
    )
    street = models.CharField(
        _('Улица'),
        max_length=200,
    )
    building = models.CharField(
        _('Дом'),
        max_length=20,
    )
    apartment = models.CharField(
        _('Квартира/Офис'),
        max_length=20,
        blank=True,
    )
    postal_code = models.CharField(
        _('Почтовый индекс'),
        max_length=10,
        blank=True,
    )
    
    # Geo
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        blank=True,
        null=True,
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        blank=True,
        null=True,
    )
    
    # Flags
    is_default = models.BooleanField(
        _('По умолчанию'),
        default=False,
    )
    
    # Timestamps
    created_at = models.DateTimeField(_('Создан'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Обновлён'), auto_now=True)
    
    class Meta:
        verbose_name = _('Адрес')
        verbose_name_plural = _('Адреса')
        ordering = ['-is_default', 'city']
    
    def __str__(self):
        return f"{self.city}, {self.street}, {self.building}"
    
    def save(self, *args, **kwargs):
        # Ensure only one default address per type
        if self.is_default:
            Address.objects.filter(
                user=self.user,
                address_type=self.address_type,
                is_default=True
            ).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)
