"""
Calculator models for ElectroShield project.
Engineering calculator for cabinet/shield cost calculation.
"""

from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class CalculatorConfig(models.Model):
    """
    Calculator configuration and coefficients.
    """
    
    name = models.CharField(
        _('Название конфигурации'),
        max_length=200,
    )
    
    # Assembly coefficients
    assembly_coefficient_simple = models.DecimalField(
        _('Коэффициент сборки (простая схема)'),
        max_digits=5,
        decimal_places=2,
        default=1.2,
    )
    assembly_coefficient_medium = models.DecimalField(
        _('Коэффициент сборки (средняя сложность)'),
        max_digits=5,
        decimal_places=2,
        default=1.5,
    )
    assembly_coefficient_complex = models.DecimalField(
        _('Коэффициент сборки (сложная схема)'),
        max_digits=5,
        decimal_places=2,
        default=2.0,
    )
    
    # Urgency coefficients
    urgency_coefficient_normal = models.DecimalField(
        _('Коэффициент срочности (обычный)'),
        max_digits=5,
        decimal_places=2,
        default=1.0,
    )
    urgency_coefficient_urgent = models.DecimalField(
        _('Коэффициент срочности (срочный)'),
        max_digits=5,
        decimal_places=2,
        default=1.2,
    )
    
    # Delivery settings
    delivery_base_price = models.DecimalField(
        _('Базовая стоимость доставки'),
        max_digits=10,
        decimal_places=2,
        default=500.00,
    )
    delivery_per_kg = models.DecimalField(
        _('Стоимость доставки за кг'),
        max_digits=10,
        decimal_places=2,
        default=50.00,
    )
    
    is_active = models.BooleanField(_('Активна'), default=True)
    created_at = models.DateTimeField(_('Создана'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Обновлена'), auto_now=True)
    
    class Meta:
        verbose_name = _('Конфигурация калькулятора')
        verbose_name_plural = _('Конфигурации калькулятора')
    
    def __str__(self):
        return self.name


class CalculationResult(models.Model):
    """
    Calculator result (saved calculations).
    """
    
    class CabinetType(models.TextChoices):
        CONTROL_CABINET = 'control_cabinet', _('Шкаф управления (ЩУ)')
        AVR = 'avr', _('Автоматический ввод резерва (АВР)')
        DISTRIBUTION = 'distribution', _('Распределительный щит (ЩР/ЩО)')
        PUMP_CONTROL = 'pump_control', _('Шкаф управления насосами (ШАУ/ШУВ)')
        POWER_BOX = 'power_box', _('Ящик силовой (ЯРП/ЯРВ)')
        INPUT_DISTRIBUTION = 'input_distribution', _('Вводно-распределительное устройство (ВРУ)')
        METERING = 'metering', _('Щит учета электроэнергии (ЩУЭ)')
        CUSTOM = 'custom', _('Нестандартный щит')
    
    class ExecutionType(models.TextChoices):
        WALL_MOUNTED = 'wall_mounted', _('Навесной')
        FLOOR_STANDING = 'floor_standing', _('Напольный (сейф)')
        BUILT_IN = 'built_in', _('Встраиваемый')
    
    class MaterialType(models.TextChoices):
        METAL = 'metal', _('Металл (окрашенный)')
        STAINLESS = 'stainless', _('Нержавеющая сталь')
        PLASTIC = 'plastic', _('Пластик')
    
    # User
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='calculations',
        verbose_name=_('Пользователь'),
        null=True,
        blank=True,
    )
    
    # Session ID (for anonymous users)
    session_id = models.CharField(
        _('ID сессии'),
        max_length=100,
        blank=True,
    )
    
    # Cabinet type
    cabinet_type = models.CharField(
        _('Тип изделия'),
        max_length=30,
        choices=CabinetType.choices,
    )
    
    # Technical parameters
    rated_current = models.IntegerField(
        _('Номинальный ток (А)'),
    )
    number_of_inputs = models.PositiveSmallIntegerField(
        _('Количество вводов'),
        default=1,
    )
    has_avr = models.BooleanField(
        _('Наличие АВР'),
        default=False,
    )
    execution_type = models.CharField(
        _('Тип исполнения'),
        max_length=20,
        choices=ExecutionType.choices,
    )
    ip_rating = models.CharField(
        _('Степень защиты IP'),
        max_length=10,
    )
    climate_execution = models.CharField(
        _('Климатическое исполнение'),
        max_length=20,
        blank=True,
    )
    material = models.CharField(
        _('Материал корпуса'),
        max_length=20,
        choices=MaterialType.choices,
    )
    mounting_type = models.CharField(
        _('Способ монтажа'),
        max_length=20,
        choices=[
            ('floor', _('Напольный')),
            ('wall', _('Настенный')),
            ('built_in', _('Встраиваемый')),
        ],
    )
    number_of_outgoing_lines = models.PositiveIntegerField(
        _('Количество отходящих линий'),
    )
    
    # Control options
    has_gsm = models.BooleanField(_('GSM-модуль'), default=False)
    has_ethernet = models.BooleanField(_('Ethernet'), default=False)
    has_wifi = models.BooleanField(_('Wi-Fi'), default=False)
    
    # Brand selection
    brand = models.ForeignKey(
        'catalog.Brand',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='calculations',
        verbose_name=_('Бренд'),
    )
    
    # Calculated values
    base_price = models.DecimalField(
        _('Базовая стоимость корпуса'),
        max_digits=10,
        decimal_places=2,
    )
    components_price = models.DecimalField(
        _('Стоимость комплектующих'),
        max_digits=10,
        decimal_places=2,
    )
    assembly_price = models.DecimalField(
        _('Стоимость сборки'),
        max_digits=10,
        decimal_places=2,
    )
    delivery_price = models.DecimalField(
        _('Стоимость доставки'),
        max_digits=10,
        decimal_places=2,
        default=0,
    )
    total_price = models.DecimalField(
        _('Итоговая стоимость'),
        max_digits=12,
        decimal_places=2,
    )
    
    # Physical properties
    estimated_weight = models.DecimalField(
        _('Ориентировочный вес (кг)'),
        max_digits=8,
        decimal_places=2,
        blank=True,
        null=True,
    )
    dimensions = models.JSONField(
        _('Габариты (ВхШхГ мм)'),
        blank=True,
        null=True,
    )
    
    # Manufacturing time
    manufacturing_days = models.PositiveIntegerField(
        _('Срок изготовления (рабочих дней)'),
    )
    
    # Status
    is_saved = models.BooleanField(
        _('Сохранено в ЛК'),
        default=False,
    )
    is_converted_to_order = models.BooleanField(
        _('Конвертировано в заказ'),
        default=False,
    )
    
    # Timestamps
    created_at = models.DateTimeField(_('Создан'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Обновлён'), auto_now=True)
    
    class Meta:
        verbose_name = _('Расчёт калькулятора')
        verbose_name_plural = _('Расчёты калькулятора')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Расчёт {self.id}: {self.get_cabinet_type_display()} - {self.total_price} ₽"


class CalculationItem(models.Model):
    """
    Individual items in a calculation (components).
    """
    
    calculation = models.ForeignKey(
        CalculationResult,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name=_('Расчёт'),
    )
    
    product = models.ForeignKey(
        'catalog.Product',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='calculation_items',
        verbose_name=_('Товар'),
    )
    
    # Manual entry (if product not in catalog)
    name = models.CharField(
        _('Наименование'),
        max_length=500,
    )
    sku = models.CharField(
        _('Артикул'),
        max_length=100,
        blank=True,
    )
    
    quantity = models.PositiveIntegerField(
        _('Количество'),
    )
    unit_price = models.DecimalField(
        _('Цена за единицу'),
        max_digits=10,
        decimal_places=2,
    )
    total_price = models.DecimalField(
        _('Итого'),
        max_digits=10,
        decimal_places=2,
    )
    
    # Category for grouping
    category = models.CharField(
        _('Категория'),
        max_length=100,
        blank=True,
        help_text=_('Например: Автоматы, УЗО, Контакторы'),
    )
    
    created_at = models.DateTimeField(_('Создан'), auto_now_add=True)
    
    class Meta:
        verbose_name = _('Позиция расчёта')
        verbose_name_plural = _('Позиции расчёта')
        ordering = ['category', 'name']
    
    def __str__(self):
        return f"{self.name} x{self.quantity}"
