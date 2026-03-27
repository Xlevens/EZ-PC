from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('pcs/', views.pc_list, name='pc_list'),
    path('rooms/', views.room_list, name='room_list'),
    path('book-pc/<int:pc_id>/', views.book_pc, name='book_pc'),
    path('book-room/<int:room_id>/', views.book_room, name='book_room'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('cancel-booking/<int:booking_id>/', views.cancel_booking, name='cancel_booking'),
    path('calculate-price/', views.calculate_price, name='calculate_price'),
]