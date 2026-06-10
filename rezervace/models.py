from django.core.validators import MaxValueValidator, MinValueValidator
from django.conf import settings
from django.db import models


class PaymentMethod(models.Model):
    PAYMENT_CHOICES = [
        ('card', 'Karta'),
        ('cash', 'Hotovost'),
        ('transfer', 'Převod'),
    ]
    name = models.CharField(
        max_length=20, choices=PAYMENT_CHOICES, unique=True,
        verbose_name='Název platby',
        help_text='Vyberte způsob platby',
    )
    description = models.TextField(
        blank=True, null=True,
        verbose_name='Popis',
    )

    class Meta:
        ordering = ['name']
        verbose_name = 'Způsob platby'
        verbose_name_plural = 'Způsoby platby'

    def __str__(self):
        return self.get_name_display()


class Customer(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='Uživatelský účet',
        help_text='Propojení s přihlašovacím účtem',
    )
    first_name = models.CharField(
        max_length=100,
        verbose_name='Jméno',
        help_text='Zadejte jméno zákazníka',
        error_messages={'blank': 'Jméno zákazníka musí být vyplněno'},
    )
    last_name = models.CharField(
        max_length=100,
        verbose_name='Příjmení',
        help_text='Zadejte příjmení zákazníka',
        error_messages={'blank': 'Příjmení zákazníka musí být vyplněno'},
    )
    email = models.EmailField(
        unique=True,
        verbose_name='E-mail',
        help_text='Zadejte e-mailovou adresu',
        error_messages={'blank': 'E-mail musí být vyplněn'},
    )
    phone = models.CharField(
        max_length=20, unique=True,
        verbose_name='Telefon',
        help_text='Zadejte telefonní číslo',
        error_messages={'blank': 'Telefon musí být vyplněn'},
    )
    birth_date = models.DateField(
        blank=True, null=True,
        verbose_name='Datum narození',
    )
    registered_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Registrován od',
    )

    class Meta:
        ordering = ['last_name', 'first_name']
        verbose_name = 'Zákazník'
        verbose_name_plural = 'Zákazníci'

    def __str__(self):
        return f'{self.first_name} {self.last_name}'


class Room(models.Model):
    ROOM_TYPES = [
        ('single', 'Jednolůžkový'),
        ('double', 'Dvoulůžkový'),
        ('suite', 'Čtyřlůžkový'),
    ]
    room_number = models.CharField(
        max_length=10, unique=True,
        verbose_name='Číslo pokoje',
        help_text='Zadejte číslo pokoje',
        error_messages={'blank': 'Číslo pokoje musí být vyplněno'},
    )
    capacity = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)],
        verbose_name='Kapacita',
        help_text='Zadejte maximální počet osob (1–10)',
        error_messages={'blank': 'Kapacita musí být vyplněna'},
    )
    price_per_night = models.DecimalField(
        max_digits=8, decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name='Cena za noc',
        help_text='Zadejte cenu za jednu noc',
        error_messages={'blank': 'Cena za noc musí být vyplněna'},
    )
    room_type = models.CharField(
        max_length=10, choices=ROOM_TYPES,
        verbose_name='Typ pokoje',
        help_text='Vyberte typ pokoje',
    )
    description = models.TextField(
        blank=True, null=True,
        verbose_name='Popis',
    )
    image = models.ImageField(
        upload_to='rooms/', blank=True, null=True,
        verbose_name='Fotografie',
    )

    class Meta:
        ordering = ['room_number']
        verbose_name = 'Pokoj'
        verbose_name_plural = 'Pokoje'

    def __str__(self):
        return f'Pokoj {self.room_number} ({self.get_room_type_display()})'


class Service(models.Model):
    name = models.CharField(
        max_length=100,
        verbose_name='Název služby',
        help_text='Zadejte název služby',
        error_messages={'blank': 'Název služby musí být vyplněn'},
    )
    price = models.DecimalField(
        max_digits=8, decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name='Cena',
        help_text='Zadejte cenu služby',
        error_messages={'blank': 'Cena musí být vyplněna'},
    )
    description = models.TextField(
        blank=True, null=True,
        verbose_name='Popis',
    )

    class Meta:
        ordering = ['name']
        verbose_name = 'Služba'
        verbose_name_plural = 'Služby'

    def __str__(self):
        return self.name


class Reservation(models.Model):
    customer = models.ForeignKey(
        Customer, on_delete=models.CASCADE,
        verbose_name='Zákazník',
    )
    room = models.ForeignKey(
        Room, on_delete=models.CASCADE,
        verbose_name='Pokoj',
    )
    check_in = models.DateField(
        verbose_name='Datum příjezdu',
        help_text='Zadejte datum příjezdu',
        error_messages={'blank': 'Datum příjezdu musí být vyplněno'},
    )
    check_out = models.DateField(
        verbose_name='Datum odjezdu',
        help_text='Zadejte datum odjezdu',
        error_messages={'blank': 'Datum odjezdu musí být vyplněno'},
    )
    total_price = models.DecimalField(
        max_digits=10, decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name='Celková cena',
    )
    payment_method = models.ForeignKey(
        PaymentMethod, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='Způsob platby',
    )
    services = models.ManyToManyField(
        Service, through='ReservationService', blank=True,
        verbose_name='Služby',
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Vytvořeno',
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Rezervace'
        verbose_name_plural = 'Rezervace'

    def __str__(self):
        return f'Rezervace - {self.customer} ({self.check_in} - {self.check_out})'


class ReservationService(models.Model):
    reservation = models.ForeignKey(
        Reservation, on_delete=models.CASCADE,
        verbose_name='Rezervace',
    )
    service = models.ForeignKey(
        Service, on_delete=models.CASCADE,
        verbose_name='Služba',
    )
    quantity = models.IntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(99)],
        verbose_name='Množství',
        help_text='Zadejte počet kusů (1–99)',
    )

    class Meta:
        unique_together = ('reservation', 'service')
        verbose_name = 'Služba rezervace'
        verbose_name_plural = 'Služby rezervace'

    @property
    def subtotal(self):
        return self.quantity * self.service.price

    def __str__(self):
        return f'{self.service} x{self.quantity}'
