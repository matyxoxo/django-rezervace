from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages

from .forms import ReservationForm
from .models import Customer, Room, Service, Reservation, ReservationService


@login_required
def home(request):
    if request.user.is_staff:
        reservations = Reservation.objects.order_by('-created_at')[:3]
    else:
        reservations = Reservation.objects.filter(customer__user=request.user).order_by('-created_at')[:3]
    context = {
        'rooms_total': Room.objects.count(),
        'services_total': Service.objects.count(),
        'cheapest_price': Room.objects.order_by('price_per_night').first().price_per_night,
        'highlight_rooms': Room.objects.order_by('-price_per_night')[:3],
        'all_services': Service.objects.order_by('name'),
        'latest_reservations': reservations,
    }
    return render(request, 'rezervace/home.html', context)


@login_required
def room_list(request):
    rooms = Room.objects.order_by('room_number')
    return render(request, 'rezervace/rooms/room_list.html', {'rooms': rooms})


@login_required
def room_detail(request, pk):
    room = get_object_or_404(Room, pk=pk)
    context = {
        'room': room,
        'services': Service.objects.order_by('name'),
        'reservations': Reservation.objects.filter(room=room).order_by('check_in'),
    }
    return render(request, 'rezervace/rooms/room_detail.html', context)


@login_required
def reservation_list(request):
    if request.user.is_staff:
        reservations = Reservation.objects.order_by('check_in')
    else:
        reservations = Reservation.objects.filter(customer__user=request.user).order_by('check_in')
    return render(request, 'rezervace/reservations/reservation_list.html', {'reservations': reservations})


@login_required
def reservation_detail(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk)
    if not request.user.is_staff and reservation.customer.user != request.user:
        messages.error(request, 'Nemáte oprávnění k zobrazení této rezervace.')
        return redirect('rezervace:reservation_list')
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


def reservation_create(request):
    if request.method == 'POST':
        form = ReservationForm(request.POST)

        if form.is_valid():
            cd = form.cleaned_data
            room = cd['room']
            nights = (cd['check_out'] - cd['check_in']).days

            overlapping = Reservation.objects.filter(
                room=room,
                check_in__lt=cd['check_out'],
                check_out__gt=cd['check_in'],
            )
            if overlapping.exists():
                form.add_error(None, 'Tento pokoj je již v daném termínu rezervovaný.')
            else:
                if request.user.is_authenticated:
                    customer, _ = Customer.objects.get_or_create(
                        user=request.user,
                        defaults={
                            'email': cd['email'],
                            'first_name': cd['first_name'],
                            'last_name': cd['last_name'],
                            'phone': cd['phone'],
                        },
                    )
                    if customer.email != cd['email'] or customer.phone != cd['phone']:
                        customer.first_name = cd['first_name']
                        customer.last_name = cd['last_name']
                        customer.email = cd['email']
                        customer.phone = cd['phone']
                        customer.save()
                else:
                    customer = Customer.objects.filter(email=cd['email']).first()
                    if not customer:
                        customer = Customer.objects.filter(phone=cd['phone']).first()
                    if customer:
                        customer.first_name = cd['first_name']
                        customer.last_name = cd['last_name']
                        customer.email = cd['email']
                        customer.phone = cd['phone']
                        customer.save()
                    else:
                        customer = Customer.objects.create(
                            email=cd['email'],
                            first_name=cd['first_name'],
                            last_name=cd['last_name'],
                            phone=cd['phone'],
                        )

                total_price = nights * room.price_per_night
                selected_services = []

                for key, value in request.POST.items():
                    if key.startswith('service_'):
                        try:
                            qty = int(value)
                        except ValueError:
                            continue
                        if qty > 0:
                            service = get_object_or_404(Service, pk=key.removeprefix('service_'))
                            total_price += service.price * qty
                            selected_services.append((service, qty))

                reservation = Reservation.objects.create(
                    customer=customer,
                    room=room,
                    check_in=cd['check_in'],
                    check_out=cd['check_out'],
                    total_price=total_price,
                    payment_method=cd['payment_method'],
                )

                for service, qty in selected_services:
                    ReservationService.objects.create(reservation=reservation, service=service, quantity=qty)

                messages.success(request, f'Rezervace byla úspěšně vytvořena.')
                return redirect('rezervace:reservation_detail', pk=reservation.pk)
    else:
        form = ReservationForm()

    context = {
        'form': form,
        'services': Service.objects.order_by('name'),
    }
    return render(request, 'rezervace/reservations/reservation_form.html', context)
