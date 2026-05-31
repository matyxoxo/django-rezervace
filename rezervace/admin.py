from django.contrib import admin
from .models import Customer, Room, Service, PaymentMethod, Reservation, ReservationService

admin.site.register(Customer)
admin.site.register(Room)
admin.site.register(Service)
admin.site.register(PaymentMethod)
admin.site.register(Reservation)
admin.site.register(ReservationService)