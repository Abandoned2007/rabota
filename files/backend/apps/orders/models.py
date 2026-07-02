"""
Orders models for ElectroShield project.
Order management with 10-stage status model.
"""

from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class Order(models.Model):
    """
    Order model with 10-stage status lifecycle.
    """
    
    class Status(models.TextChoices):
        DRAFT = 'draft', _('Черновик')
        SUBMITTED = 'submitted', _('Отправлен на расчёт')
        DESIGNING = 'designing', _('Идёт проектирование')
        ASSEMBLY_STARTED = 'assembly_started', _('Сборка начата')
        TESTING = 'testing', _('Тестирование ОТК')
        READY_FOR_SHIPMENT = 'ready_for_shipment', _('Готов к отгрузке')
        SHIPPED = 'shipped', _('Отгрузка')
        IN_DELIVERY = 'in_delivery', _('Доставка')
        COMPLETED = 'completed', _('Выполнен')
        CLOSED = 'closed', _('Закрыт')
        CANCELLED = 'cancelled', _('Отменён')
    
    class OrderType(models.TextChoices):
        CABINET_ASSEMBLY = 'cabinet_assembly', _('Сборка шкафа')
        ELECTRICAL_INSTALLATION = 'electrical_installation', _('Электромонтаж')
        DESIGN = 'design', _('Проектирование')
        COMMISSIONING = 'commissioning', _('Пусконаладка')
        COMPLEX = 'complex', _('Комплексный заказ')
    
    # Order number
    order_number = models.CharField(
        _('Номер заказа'),
        max_length=50,
        unique=True,
        db_index=True,
    )
    
    # Client
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='orders',
        verbose_name=_('Клиент'),
    )
    
    # Contact info (for anonymous orders)
    contact_name = models.CharField(
        _('Контактное лицо'),
        max_length=200,
    )
    contact_phone = models.CharField(
        _('Телефон'),
        max_length=20,
    )
    contact_email = models.EmailField(
        _('Email'),
    )
    
    # Order type
    order_type = models.CharField(
        _('Тип заказа'),
        max_length=30,
        choices=OrderType.choices,
        default=OrderType.CABINET_ASSEMBLY,
    )
    
    # Status
    status = models.CharField(
        _('Статус'),
        max_length=30,
        choices=Status.choices,
        default=Status.DRAFT,
        db_index=True,
    )
    
    # Calculation reference
    calculation = models.ForeignKey(
        'calculator.CalculationResult',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='orders',
        verbose_name=_('Расчёт калькулятора'),
    )
    
    # Financial
    subtotal = models.DecimalField(
        _('Сумма без доставки'),
        max_digits=12,
        decimal_places=2,
        default=0,
    )
    delivery_cost = models.DecimalField(
        _('Стоимость доставки'),
        max_digits=10,
        decimal_places=2,
        default=0,
    )
    total_amount = models.DecimalField(
        _('Итоговая сумма'),
        max_digits=12,
        decimal_places=2,
        default=0,
    )
    paid_amount = models.DecimalField(
        _('Оплачено'),
        max_digits=12,
        decimal_places=2,
        default=0,
    )
    
    # Payment
    is_paid = models.BooleanField(
        _('Оплачен'),
        default=False,
    )
    payment_method = models.CharField(
        _('Способ оплаты'),
        max_length=50,
        blank=True,
        choices=[
            ('card', _('Банковская карта')),
            ('invoice', _('Счёт для юрлица')),
            ('cash', _('Наличные')),
            ('sbp', _('СБП')),
        ],
    )
    
    # Delivery
    delivery_address = models.TextField(
        _('Адрес доставки'),
        blank=True,
    )
    delivery_method = models.CharField(
        _('Способ доставки'),
        max_length=50,
        blank=True,
        choices=[
            ('pickup', _('Самовывоз')),
            ('courier', _('Курьер')),
            ('transport_company', _('Транспортная компания')),
            ('mail', _('Почта России')),
        ],
    )
    
    # Assigned staff
    assigned_manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='managed_orders',
        verbose_name=_('Назначенный менеджер'),
    )
    assigned_engineer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='engineered_orders',
        verbose_name=_('Назначенный инженер'),
    )
    
    # Comments
    client_comment = models.TextField(
        _('Комментарий клиента'),
        blank=True,
    )
    internal_comment = models.TextField(
        _('Внутренний комментарий'),
        blank=True,
        help_text=_('Не виден клиенту'),
    )
    
    # Urgency
    is_urgent = models.BooleanField(
        _('Срочный заказ'),
        default=False,
    )
    promised_date = models.DateField(
        _('Обещанная дата готовности'),
        blank=True,
        null=True,
    )
    
    # Source
    source = models.CharField(
        _('Источник заявки'),
        max_length=50,
        blank=True,
        choices=[
            ('website', _('Сайт')),
            ('phone', _('Телефон')),
            ('email', _('Email')),
            ('telegram', _('Telegram')),
            ('whatsapp', _('WhatsApp')),
            ('offline', _('Офлайн')),
        ],
    )
    
    # Timestamps
    created_at = models.DateTimeField(_('Создан'), auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(_('Обновлён'), auto_now=True)
    status_changed_at = models.DateTimeField(
        _('Дата изменения статуса'),
        auto_now=True,
    )
    
    class Meta:
        verbose_name = _('Заказ')
        verbose_name_plural = _('Заказы')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'created_at']),
            models.Index(fields=['user', 'created_at']),
        ]
    
    def __str__(self):
        return f"Заказ №{self.order_number} ({self.get_status_display()})"
    
    def save(self, *args, **kwargs):
        if not self.order_number:
            # Generate order number
            from django.utils import timezone
            year = timezone.now().year
            count = Order.objects.filter(
                created_at__year=year
            ).count() + 1
            self.order_number = f"ES-{year}-{count:06d}"
        super().save(*args, **kwargs)


class OrderItem(models.Model):
    """
    Order line items.
    """
    
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name=_('Заказ'),
    )
    
    product = models.ForeignKey(
        'catalog.Product',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='order_items',
        verbose_name=_('Товар'),
    )
    
    # Manual entry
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
    
    # For services
    is_service = models.BooleanField(
        _('Это услуга'),
        default=False,
    )
    
    created_at = models.DateTimeField(_('Создан'), auto_now_add=True)
    
    class Meta:
        verbose_name = _('Позиция заказа')
        verbose_name_plural = _('Позиции заказа')
    
    def __str__(self):
        return f"{self.name} x{self.quantity}"


class OrderStatusHistory(models.Model):
    """
    Order status change history.
    """
    
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='status_history',
        verbose_name=_('Заказ'),
    )
    
    old_status = models.CharField(
        _('Предыдущий статус'),
        max_length=30,
        choices=Order.Status.choices,
    )
    new_status = models.CharField(
        _('Новый статус'),
        max_length=30,
        choices=Order.Status.choices,
    )
    
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('Изменено пользователем'),
    )
    
    comment = models.TextField(
        _('Комментарий'),
        blank=True,
    )
    
    changed_at = models.DateTimeField(
        _('Дата изменения'),
        auto_now_add=True,
    )
    
    class Meta:
        verbose_name = _('История статусов')
        verbose_name_plural = _('История статусов')
        ordering = ['-changed_at']
    
    def __str__(self):
        return f"{self.order.order_number}: {self.old_status} → {self.new_status}"


class OrderDocument(models.Model):
    """
    Order documents (invoices, specifications, acts).
    """
    
    class DocumentType(models.TextChoices):
        INVOICE = 'invoice', _('Счёт')
        SPECIFICATION = 'specification', _('Спецификация')
        ACT = 'act', _('Акт выполненных работ')
        WAYBILL = 'waybill', _('Накладная')
        COMMERCIAL_PROPOSAL = 'commercial_proposal', _('Коммерческое предложение')
    
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='documents',
        verbose_name=_('Заказ'),
    )
    
    document_type = models.CharField(
        _('Тип документа'),
        max_length=30,
        choices=DocumentType.choices,
    )
    
    title = models.CharField(
        _('Название'),
        max_length=300,
    )
    
    file = models.FileField(
        _('Файл'),
        upload_to='orders/documents/',
    )
    
    is_signed = models.BooleanField(
        _('Подписан ЭЦП'),
        default=False,
    )
    
    created_at = models.DateTimeField(_('Создан'), auto_now_add=True)
    
    class Meta:
        verbose_name = _('Документ заказа')
        verbose_name_plural = _('Документы заказов')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} ({self.get_document_type_display()})"
