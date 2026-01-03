from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages
from django.http import JsonResponse
from datetime import datetime
from .models import PC, Room, Booking


def home(request):
    """Home page view showing featured PCs and rooms"""
    pcs = PC.objects.filter(is_available=True)[:6]
    rooms = Room.objects.filter(is_available=True)[:6]
    context = {
        'pcs': pcs,
        'rooms': rooms,
    }
    return render(request, 'rentals/home.html', context)


def register(request):
    """User registration view"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('home')
        else:
            messages.error(request, 'Registration failed. Please check the form.')
    else:
        form = UserCreationForm()
    
    return render(request, 'rentals/register.html', {'form': form})


def user_login(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                return redirect('home')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    
    return render(request, 'rentals/login.html', {'form': form})


def user_logout(request):
    """User logout view"""
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


def pc_list(request):
    """Display list of all available PCs"""
    pcs = PC.objects.filter(is_available=True)
    return render(request, 'rentals/pc_list.html', {'pcs': pcs})


def room_list(request):
    """Display list of all available rooms"""
    rooms = Room.objects.filter(is_available=True)
    return render(request, 'rentals/room_list.html', {'rooms': rooms})


@login_required
def book_pc(request, pc_id):
    """Handle PC booking"""
    pc = get_object_or_404(PC, id=pc_id, is_available=True)
    
    if request.method == 'POST':
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')
        notes = request.POST.get('notes', '')
        
        try:
            start = datetime.strptime(start_date, '%Y-%m-%d').date()
            end = datetime.strptime(end_date, '%Y-%m-%d').date()
            
            if start < datetime.now().date():
                messages.error(request, 'Start date cannot be in the past.')
                return redirect('book_pc', pc_id=pc_id)
            
            if end < start:
                messages.error(request, 'End date must be after start date.')
                return redirect('book_pc', pc_id=pc_id)
            
            days = (end - start).days + 1
            total_price = pc.daily_price * days
            
            booking = Booking.objects.create(
                user=request.user,
                item_type='PC',
                pc=pc,
                start_date=start,
                end_date=end,
                total_price=total_price,
                notes=notes
            )
            
            messages.success(request, f'Booking successful! Total: ${total_price}')
            return redirect('my_bookings')
            
        except ValueError:
            messages.error(request, 'Invalid date format.')
            return redirect('book_pc', pc_id=pc_id)
    
    return render(request, 'rentals/book_pc.html', {'pc': pc})


@login_required
def book_room(request, room_id):
    """Handle room booking"""
    room = get_object_or_404(Room, id=room_id, is_available=True)
    
    if request.method == 'POST':
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')
        notes = request.POST.get('notes', '')
        
        try:
            start = datetime.strptime(start_date, '%Y-%m-%d').date()
            end = datetime.strptime(end_date, '%Y-%m-%d').date()
            
            if start < datetime.now().date():
                messages.error(request, 'Start date cannot be in the past.')
                return redirect('book_room', room_id=room_id)
            
            if end < start:
                messages.error(request, 'End date must be after start date.')
                return redirect('book_room', room_id=room_id)
            
            days = (end - start).days + 1
            total_price = room.daily_price * days
            
            booking = Booking.objects.create(
                user=request.user,
                item_type='ROOM',
                room=room,
                start_date=start,
                end_date=end,
                total_price=total_price,
                notes=notes
            )
            
            messages.success(request, f'Booking successful! Total: ${total_price}')
            return redirect('my_bookings')
            
        except ValueError:
            messages.error(request, 'Invalid date format.')
            return redirect('book_room', room_id=room_id)
    
    return render(request, 'rentals/book_room.html', {'room': room})


@login_required
def my_bookings(request):
    """Display all bookings for the logged-in user"""
    bookings = Booking.objects.filter(user=request.user)
    return render(request, 'rentals/my_bookings.html', {'bookings': bookings})


@login_required
def cancel_booking(request, booking_id):
    """Cancel a pending booking"""
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    
    if booking.status == 'PENDING':
        booking.status = 'CANCELLED'
        booking.save()
        messages.success(request, 'Booking cancelled successfully.')
    else:
        messages.error(request, 'Cannot cancel this booking.')
    
    return redirect('my_bookings')


def calculate_price(request):
    """AJAX endpoint for real-time price calculation"""
    if request.method == 'GET':
        item_type = request.GET.get('type')
        item_id = request.GET.get('id')
        start_date = request.GET.get('start')
        end_date = request.GET.get('end')
        
        try:
            start = datetime.strptime(start_date, '%Y-%m-%d').date()
            end = datetime.strptime(end_date, '%Y-%m-%d').date()
            days = (end - start).days + 1
            
            if item_type == 'pc':
                pc = PC.objects.get(id=item_id)
                total = pc.daily_price * days
            else:
                room = Room.objects.get(id=item_id)
                total = room.daily_price * days
            
            return JsonResponse({
                'success': True,
                'days': days,
                'total': float(total)
            })
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    
    return JsonResponse({'success': False})