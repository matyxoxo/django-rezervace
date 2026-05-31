from django.shortcuts import render, get_object_or_404

from .models import Room, Service, Reservation, ReservationService


def home(request):
    context = {
        'rooms_total': Room.objects.count(),
        'services_total': Service.objects.count(),
        'cheapest_price': Room.objects.order_by('price_per_night').first().price_per_night,
        'highlight_rooms': Room.objects.order_by('-price_per_night')[:3],
        'all_services': Service.objects.order_by('name'),
        'latest_reservations': Reservation.objects.order_by('-created_at')[:3],
    }
    return render(request, 'rezervace/home.html', context)


def room_list(request):
    rooms = Room.objects.order_by('room_number')
    return render(request, 'rezervace/rooms/room_list.html', {'rooms': rooms})


def room_detail(request, pk):
    room = get_object_or_404(Room, pk=pk)
    context = {
        'room': room,
        'services': Service.objects.order_by('name'),
        'reservations': Reservation.objects.filter(room=room).order_by('check_in'),
    }
    return render(request, 'rezervace/rooms/room_detail.html', context)


def reservation_list(request):
    reservations = Reservation.objects.order_by('check_in')
    return render(request, 'rezervace/reservations/reservation_list.html', {'reservations': reservations})


def reservation_detail(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk)
    items = ReservationService.objects.filter(reservation=reservation)
    nights = (reservation.check_out - reservation.check_in).days
    accommodation = nights * reservation.room.price_per_night
    services_sum = sum(i.quantity * i.service.price for i in items)
    context = {
        'reservation': reservation,
        'items': items,
        'nights': nights,
        'accommodation': accommodation,
        'services_sum': services_sum,
    }
    return render(request, 'rezervace/reservations/reservation_detail.html', context)
