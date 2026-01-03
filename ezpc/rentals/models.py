from django.db import models
from django.contrib.auth.models import User
from datetime import date


class PC(models.Model):
    name = models.CharField(max_length=100)
    specifications = models.TextField()
    daily_price = models.DecimalField(max_digits=10, decimal_places=2)
    is_available = models.BooleanField(default=True)
    image = models.ImageField(upload_to='pc_images/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "PC"
        verbose_name_plural = "PCs"


class Room(models.Model):
    room_name = models.CharField(max_length=100)
    number_of_pcs = models.IntegerField()
    daily_price = models.DecimalField(max_digits=10, decimal_places=2)
    is_available = models.BooleanField(default=True)
    address = models.CharField(max_length=200)
    image = models.ImageField(upload_to='room_images/', blank=True, null=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.room_name


class Booking(models.Model):
    ITEM_TYPE_CHOICES = [
        ('PC', 'PC'),
        ('ROOM', 'Room'),
    ]

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('CONFIRMED', 'Confirmed'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='bookings'
    )

    item_type = models.CharField(max_length=10, choices=ITEM_TYPE_CHOICES)
    pc = models.ForeignKey(
        PC,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='bookings'
    )
    room = models.ForeignKey(
        Room,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='bookings'
    )

    start_date = models.DateField()
    end_date = models.DateField()

    # 🔥 NEW FIELDS
    address = models.CharField(max_length=255)
    postal_code = models.CharField(max_length=20)
    phone_number = models.CharField(max_length=20)

    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)

    def __str__(self):
        item = self.pc if self.item_type == 'PC' else self.room
        return f"{self.user.username} - {item} ({self.start_date} to {self.end_date})"

    def calculate_days(self):
        return (self.end_date - self.start_date).days + 1

    def save(self, *args, **kwargs):
        if not self.total_price:
            days = self.calculate_days()
            if self.item_type == 'PC' and self.pc:
                self.total_price = self.pc.daily_price * days
            elif self.item_type == 'ROOM' and self.room:
                self.total_price = self.room.daily_price * days
        super().save(*args, **kwargs)

    class Meta:
        ordering = ['-created_at']
