"""
Warehouse models for ElectroShield project.
Stock management with reservations and movements.
"""

from django.db import models
from django.utils.translation import gettext_lazy as _


class StockItem(models.Model):
    """
    Stock item for a product.
    """
    
    product = models.OneToOneField(
        'catalog.Product',
        on_delete=models.CASCADE,
        related_name='stock_item',
        verbose_name=_('Товар'),
    )
    
    quantity_available = models.PositiveIntegerField(
        _('Доступно'),
        default=0,
    )
    quantity_reserved = models.PositiveIntegerField(
        _('Зарезервировано'),
        default=0,
    )
    quantity_defective = models.PositiveIntegerField(
        _('Брак'),
        default=0,
    )
    
    # Critical threshold
    critical_threshold = models.PositiveIntegerField(
        _('Критический остаток'),
        default=5,
        help_text=_('При достижении этого порога отправляется уведомление'),
    )
    
    # Location
    warehouse_location = models.CharField(
        _('Место на складе'),
        max_length=100,
        blank=True,
        help_text=_('Стеллаж, полка, ячейка'),
    )
    
    # Timestamps
    last_restock_date = models.DateField(
        _('Дата последнего пополнения'),
        blank=True,
        null=True,
    )
    created_at = models.DateTimeField(_('Создан'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Обновлён'), auto_now=True)
    
    class Meta:
        verbose_name = _('Остаток на складе')
        verbose_name_plural = _('Остатки на складе')
    
    def __str__(self):
        return f"{self.product.sku}: {self.quantity_available} шт."
    
    @property
    def is_critical(self):
        return self.quantity_available <= self.critical_threshold
    
    @property
    def is_out_of_stock(self):
        return self.quantity_available == 0


class StockReservation(models.Model):
    """
    Temporary stock reservation (30 min timer).
    """
    
    class ReservationStatus(models.TextChoices):
        ACTIVE = 'active', _('Активен')
        EXPIRED = 'expired', _('Истёк')
        CONVERTED = 'converted', _('Конвертирован в заказ')
        CANCELLED = 'cancelled', _('Отменён')
    
    product = models.ForeignKey(
        'catalog.Product',
        on_delete=models.CASCADE,
        related_name='reservations',
        verbose_name=_('Товар'),
    )
    
    quantity = models.PositiveIntegerField(
        _('Количество'),
    )
    
    status = models.CharField(
        _('Статус'),
        max_length=20,
        choices=ReservationStatus.choices,
        default=ReservationStatus.ACTIVE,
    )
    
    # User session
    session_id = models.CharField(
        _('ID сессии'),
        max_length=100,
    )
    user = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reservations',
        verbose_name=_('Пользователь'),
    )
    
    # Timer
    reserved_at = models.DateTimeField(
        _('Зарезервировано'),
        auto_now_add=True,
    )
    expires_at = models.DateTimeField(
        _('Истекает'),
    )
    
    # Linked order (if converted)
    order = models.ForeignKey(
        'orders.Order',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reservations',
        verbose_name=_('Заказ'),
    )
    
    class Meta:
        verbose_name = _('Резерв товара')
        verbose_name_plural = _('Резервы товаров')
        ordering = ['-reserved_at']
    
    def __str__(self):
        return f"Резерв {self.product.sku}: {self.quantity} шт."


class StockMovement(models.Model):
    """
    Stock movement log (incoming, outgoing, returns).
    """
    
    class MovementType(models.TextChoices):
        INCOME = 'income', _('Приход')
        OUTCOME = 'outcome', _('Расход')
        RETURN = 'return', _('Возврат')
        ADJUSTMENT = 'adjustment', _('Корректировка')
    
    product = models.ForeignKey(
        'catalog.Product',
        on_delete=models.CASCADE,
        related_name='movements',
        verbose_name=_('Товар'),
    )
    
    movement_type = models.CharField(
        _('Тип движения'),
        max_length=20,
        choices=MovementType.choices,
    )
    
    quantity = models.IntegerField(
        _('Количество'),
        help_text=_('Положительное для прихода, отрицательное для расхода'),
    )
    
    reason = models.CharField(
        _('Причина'),
        max_length=300,
    )
    
    # References
    order = models.ForeignKey(
        'orders.Order',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='stock_movements',
        verbose_name=_('Заказ'),
    )
    
    performed_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('Выполнено'),
    )
    
    created_at = models.DateTimeField(_('Дата'), auto_now_add=True)
    
    class Meta:
        verbose_name = _('Движение товара')
        verbose_name_plural = _('Движения товаров')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.product.sku}: {self.get_movement_type_display()} {self.quantity} шт."
