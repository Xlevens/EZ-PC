from django.contrib import admin
from django.utils.html import format_html
from .models import PC, Room, Booking


# ===================== PC ADMIN =====================
@admin.register(PC)
class PCAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'daily_price',
        'is_available',
        'image_preview',
        'created_at'
    )
    list_filter = ('is_available', 'created_at')
    search_fields = ('name', 'specifications')
    list_editable = ('is_available',)
    readonly_fields = ('image_preview',)

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="50" height="50" style="object-fit:cover;border-radius:6px;" />',
                obj.image.url
            )
        return "No Image"

    image_preview.short_description = 'Image Preview'

    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'specifications', 'daily_price', 'is_available')
        }),
        ('Image', {
            'fields': ('image', 'image_preview')
        }),
    )


# ===================== ROOM ADMIN =====================
@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = (
        'room_name',
        'address',
        'number_of_pcs',
        'daily_price',
        'is_available',
        'image_preview',
        'created_at'
    )
    list_filter = ('is_available', 'created_at')
    search_fields = ('room_name', 'address', 'description')
    list_editable = ('is_available',)
    readonly_fields = ('image_preview',)

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="50" height="50" style="object-fit:cover;border-radius:6px;" />',
                obj.image.url
            )
        return "No Image"

    image_preview.short_description = 'Image Preview'

    fieldsets = (
        ('Basic Information', {
            'fields': (
                'room_name',
                'address',
                'number_of_pcs',
                'daily_price',
                'is_available'
            )
        }),
        ('Image', {
            'fields': ('image', 'image_preview')
        }),
        ('Description', {
            'fields': ('description',),
            'classes': ('collapse',)
        }),
    )


# ===================== BOOKING ADMIN =====================
@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        'user',
        'item_type',
        'get_item_name',
        'start_date',
        'end_date',
        'total_price',
        'status',
        'phone_number',
        'created_at'
    )

    list_filter = ('item_type', 'status', 'created_at')
    search_fields = (
        'user__username',
        'pc__name',
        'room__room_name',
        'phone_number',
        'address'
    )
    list_editable = ('status',)
    readonly_fields = ('total_price', 'created_at')

    def get_item_name(self, obj):
        if obj.item_type == 'PC' and obj.pc:
            return obj.pc.name
        if obj.item_type == 'ROOM' and obj.room:
            return obj.room.room_name
        return 'N/A'

    get_item_name.short_description = 'Item'

    fieldsets = (
        ('Booking Information', {
            'fields': (
                'user',
                'item_type',
                'pc',
                'room',
                'status'
            )
        }),
        ('Rental Period', {
            'fields': (
                'start_date',
                'end_date'
            )
        }),
        ('Customer Contact Information', {
            'fields': (
                'address',
                'postal_code',
                'phone_number'
            )
        }),
        ('Pricing', {
            'fields': ('total_price',)
        }),
        ('Additional Information', {
            'fields': ('notes', 'created_at'),
            'classes': ('collapse',)
        }),
    )
