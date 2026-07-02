"""
Catalog models for ElectroShield project.
Hierarchical product catalog with brands, series, and characteristics.
"""

from django.db import models
from django.utils.translation import gettext_lazy as _
from mptt.models import MPTTModel, TreeForeignKey


class Brand(models.Model):
    """
    Manufacturer brand (ABB, Schneider, IEK, etc.).
    """
    
    name = models.CharField(
        _('Название бренда'),
        max_length=200,
        unique=True,
    )
    slug = models.SlugField(
        _('URL'),
        max_length=200,
        unique=True,
    )
    logo = models.ImageField(
        _('Логотип'),
        upload_to='brands/logos/',
        blank=True,
        null=True,
    )
    description = models.TextField(
        _('Описание'),
        blank=True,
    )
    website = models.URLField(
        _('Сайт производителя'),
        blank=True,
    )
    country = models.CharField(
        _('Страна производства'),
        max_length=100,
        blank=True,
    )
    
    # Price coefficient (premium/economy)
    price_coefficient = models.DecimalField(
        _('Коэффициент цены'),
        max_digits=5,
        decimal_places=2,
        default=1.00,
        help_text=_('Множитель базовой цены'),
    )
    
    is_active = models.BooleanField(_('Активен'), default=True)
    created_at = models.DateTimeField(_('Создан'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Обновлён'), auto_now=True)
    
    class Meta:
        verbose_name = _('Бренд')
        verbose_name_plural = _('Бренды')
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Series(models.Model):
    """
    Product series within a brand (e.g., ABB S200, Schneider iC60N).
    """
    
    brand = models.ForeignKey(
        Brand,
        on_delete=models.CASCADE,
        related_name='series',
        verbose_name=_('Бренд'),
    )
    name = models.CharField(
        _('Название серии'),
        max_length=200,
    )
    slug = models.SlugField(
        _('URL'),
        max_length=200,
    )
    description = models.TextField(
        _('Описание серии'),
        blank=True,
    )
    
    is_active = models.BooleanField(_('Активна'), default=True)
    created_at = models.DateTimeField(_('Создана'), auto_now_add=True)
    
    class Meta:
        verbose_name = _('Серия')
        verbose_name_plural = _('Серии')
        unique_together = ['brand', 'slug']
        ordering = ['brand', 'name']
    
    def __str__(self):
        return f"{self.brand.name} {self.name}"


class Category(MPTTModel):
    """
    Hierarchical product categories using MPTT.
    """
    
    name = models.CharField(
        _('Название категории'),
        max_length=200,
    )
    slug = models.SlugField(
        _('URL'),
        max_length=200,
        unique=True,
    )
    parent = TreeForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='children',
        verbose_name=_('Родительская категория'),
    )
    
    image = models.ImageField(
        _('Изображение'),
        upload_to='categories/',
        blank=True,
        null=True,
    )
    description = models.TextField(
        _('Описание'),
        blank=True,
    )
    
    # SEO
    meta_title = models.CharField(
        _('Meta Title'),
        max_length=200,
        blank=True,
    )
    meta_description = models.TextField(
        _('Meta Description'),
        blank=True,
    )
    
    # Display
    order = models.PositiveIntegerField(
        _('Порядок отображения'),
        default=0,
    )
    is_active = models.BooleanField(_('Активна'), default=True)
    show_on_homepage = models.BooleanField(
        _('Показывать на главной'),
        default=False,
    )
    
    # Timestamps
    created_at = models.DateTimeField(_('Создана'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Обновлена'), auto_now=True)
    
    class MPTTMeta:
        order_insertion_by = ['order']
    
    class Meta:
        verbose_name = _('Категория')
        verbose_name_plural = _('Категории')
    
    def __str__(self):
        return self.name


class Product(models.Model):
    """
    Product model (components, cabinets, cables, etc.).
    """
    
    class ProductType(models.TextChoices):
        COMPONENT = 'component', _('Комплектующее')
        CABINET = 'cabinet', _('Шкаф/Щит')
        CABLE = 'cable', _('Кабель')
        ACCESSORY = 'accessory', _('Аксессуар')
    
    # Basic info
    sku = models.CharField(
        _('Артикул'),
        max_length=100,
        unique=True,
        db_index=True,
    )
    name = models.CharField(
        _('Название'),
        max_length=500,
    )
    slug = models.SlugField(
        _('URL'),
        max_length=500,
        unique=True,
    )
    product_type = models.CharField(
        _('Тип товара'),
        max_length=20,
        choices=ProductType.choices,
        default=ProductType.COMPONENT,
        db_index=True,
    )
    
    # Relations
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='products',
        verbose_name=_('Категория'),
    )
    brand = models.ForeignKey(
        Brand,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='products',
        verbose_name=_('Бренд'),
    )
    series = models.ForeignKey(
        Series,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='products',
        verbose_name=_('Серия'),
    )
    
    # Description
    short_description = models.TextField(
        _('Краткое описание'),
        blank=True,
        max_length=1000,
    )
    description = models.TextField(
        _('Полное описание'),
        blank=True,
    )
    
    # Pricing
    price = models.DecimalField(
        _('Цена'),
        max_digits=10,
        decimal_places=2,
    )
    old_price = models.DecimalField(
        _('Старая цена'),
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        help_text=_('Для отображения скидки'),
    )
    purchase_price = models.DecimalField(
        _('Закупочная цена'),
        max_digits=10,
        decimal_places=2,
        help_text=_('Только для внутренних целей'),
    )
    
    # Technical specifications (JSON for flexibility)
    specifications = models.JSONField(
        _('Технические характеристики'),
        default=dict,
        blank=True,
        help_text=_('JSON с характеристиками: ток, напряжение, габариты и т.д.'),
    )
    
    # Physical properties
    weight = models.DecimalField(
        _('Вес (кг)'),
        max_digits=8,
        decimal_places=3,
        blank=True,
        null=True,
    )
    dimensions = models.JSONField(
        _('Габариты (ВхШхГ мм)'),
        blank=True,
        null=True,
        help_text=_('{"height": 100, "width": 200, "depth": 150}'),
    )
    
    # Electrical specs (common fields)
    rated_current = models.IntegerField(
        _('Номинальный ток (А)'),
        blank=True,
        null=True,
        db_index=True,
    )
    rated_voltage = models.IntegerField(
        _('Номинальное напряжение (В)'),
        blank=True,
        null=True,
    )
    number_of_poles = models.PositiveSmallIntegerField(
        _('Количество полюсов'),
        blank=True,
        null=True,
    )
    ip_rating = models.CharField(
        _('Степень защиты IP'),
        max_length=10,
        blank=True,
        db_index=True,
    )
    
    # Stock
    is_in_stock = models.BooleanField(
        _('В наличии'),
        default=True,
        db_index=True,
    )
    stock_quantity = models.PositiveIntegerField(
        _('Количество на складе'),
        default=0,
    )
    delivery_time_days = models.PositiveIntegerField(
        _('Срок поставки (дни)'),
        default=0,
        help_text=_('0 = в наличии, >0 = под заказ'),
    )
    
    # Media
    is_3d_model_available = models.BooleanField(
        _('Доступна 3D-модель'),
        default=False,
    )
    model_3d_file = models.FileField(
        _('3D-модель'),
        upload_to='products/3d/',
        blank=True,
        null=True,
    )
    
    # SEO
    meta_title = models.CharField(
        _('Meta Title'),
        max_length=200,
        blank=True,
    )
    meta_description = models.TextField(
        _('Meta Description'),
        blank=True,
    )
    
    # Display
    is_featured = models.BooleanField(
        _('Рекомендуемый товар'),
        default=False,
    )
    is_new = models.BooleanField(
        _('Новинка'),
        default=False,
    )
    is_sale = models.BooleanField(
        _('Распродажа'),
        default=False,
    )
    is_active = models.BooleanField(_('Активен'), default=True, db_index=True)
    
    # Timestamps
    created_at = models.DateTimeField(_('Создан'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Обновлён'), auto_now=True)
    
    class Meta:
        verbose_name = _('Товар')
        verbose_name_plural = _('Товары')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['sku']),
            models.Index(fields=['category', 'is_active']),
            models.Index(fields=['brand', 'is_active']),
            models.Index(fields=['rated_current']),
            models.Index(fields=['ip_rating']),
        ]
    
    def __str__(self):
        return f"{self.sku} - {self.name}"
    
    @property
    def discount_percentage(self):
        if self.old_price and self.old_price > self.price:
            return int((self.old_price - self.price) / self.old_price * 100)
        return 0


class ProductImage(models.Model):
    """
    Product images (multiple per product).
    """
    
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name=_('Товар'),
    )
    image = models.ImageField(
        _('Изображение'),
        upload_to='products/images/',
    )
    alt_text = models.CharField(
        _('Alt текст'),
        max_length=200,
        blank=True,
    )
    order = models.PositiveIntegerField(
        _('Порядок'),
        default=0,
    )
    is_main = models.BooleanField(
        _('Главное изображение'),
        default=False,
    )
    
    created_at = models.DateTimeField(_('Создано'), auto_now_add=True)
    
    class Meta:
        verbose_name = _('Изображение товара')
        verbose_name_plural = _('Изображения товаров')
        ordering = ['order']
    
    def __str__(self):
        return f"Image for {self.product.sku}"


class ProductDocument(models.Model):
    """
    Product documents (certificates, datasheets, manuals).
    """
    
    class DocumentType(models.TextChoices):
        DATASHEET = 'datasheet', _('Технический паспорт')
        CERTIFICATE = 'certificate', _('Сертификат')
        MANUAL = 'manual', _('Инструкция по монтажу')
        DRAWING = 'drawing', _('Чертёж/Схема')
    
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='documents',
        verbose_name=_('Товар'),
    )
    document_type = models.CharField(
        _('Тип документа'),
        max_length=20,
        choices=DocumentType.choices,
        default=DocumentType.DATASHEET,
    )
    title = models.CharField(
        _('Название'),
        max_length=300,
    )
    file = models.FileField(
        _('Файл'),
        upload_to='products/documents/',
    )
    file_size = models.PositiveIntegerField(
        _('Размер файла (байт)'),
        blank=True,
        null=True,
    )
    
    created_at = models.DateTimeField(_('Создан'), auto_now_add=True)
    
    class Meta:
        verbose_name = _('Документ товара')
        verbose_name_plural = _('Документы товаров')
        ordering = ['document_type', 'title']
    
    def __str__(self):
        return f"{self.title} ({self.get_document_type_display()})"


class ProductCharacteristic(models.Model):
    """
    Additional product characteristics (key-value pairs).
    """
    
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='characteristics',
        verbose_name=_('Товар'),
    )
    name = models.CharField(
        _('Название характеристики'),
        max_length=200,
    )
    value = models.CharField(
        _('Значение'),
        max_length=500,
    )
    unit = models.CharField(
        _('Единица измерения'),
        max_length=50,
        blank=True,
    )
    order = models.PositiveIntegerField(
        _('Порядок отображения'),
        default=0,
    )
    
    class Meta:
        verbose_name = _('Характеристика товара')
        verbose_name_plural = _('Характеристики товаров')
        ordering = ['order']
    
    def __str__(self):
        return f"{self.name}: {self.value} {self.unit}"
