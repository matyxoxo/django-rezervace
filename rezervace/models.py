from django.db import models


class PaymentMethod(models.Model):
    PAYMENT_CHOICES = [
        ('card', 'Karta'),
        ('cash', 'Hotovost'),
        ('transfer', 'Převod'),
    ]
    name = models.CharField(max_length=20, choices=PAYMENT_CHOICES, unique=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.get_name_display()


class Customer(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, unique=True)
    birth_date = models.DateField(blank=True, null=True)
    registered_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.first_name} {self.last_name}'


class Room(models.Model):
    ROOM_TYPES = [
        ('single', 'Jednolůžkový'),
        ('double', 'Dvoulůžkový'),
        ('suite', 'Čtyřlůžkový'),
    ]
    room_number = models.CharField(max_length=10, unique=True)
    capacity = models.IntegerField()
    price_per_night = models.DecimalField(max_digits=8, decimal_places=2)
    room_type = models.CharField(max_length=10, choices=ROOM_TYPES)
    description = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='rooms/', blank=True, null=True)

    def __str__(self):
        return f'Pokoj {self.room_number} ({self.get_room_type_display()})'


class Service(models.Model):
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name


class Reservation(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Čeká na potvrzení'),
        ('confirmed', 'Potvrzená'),
        ('cancelled', 'Zrušená'),
    ]
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    check_in = models.DateField()
    check_out = models.DateField()
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    reservation_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_method = models.ForeignKey(PaymentMethod, on_delete=models.SET_NULL, null=True, blank=True)
    services = models.ManyToManyField(Service, through='ReservationService', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Rezervace #{self.pk} - {self.customer}'


class ReservationService(models.Model):
    reservation = models.ForeignKey(Reservation, on_delete=models.CASCADE)
    service = models.ForeignKey(Service, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)

    class Meta:
        unique_together = ('reservation', 'service')

    @property
    def subtotal(self):
        return self.quantity * self.service.price

    def __str__(self):
        return f'{self.service} x{self.quantity}'
