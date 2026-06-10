from django.urls import path

from . import views

app_name = 'rezervace'

urlpatterns = [
    path('', views.home, name='home'),
    path('pokoje/', views.room_list, name='room_list'),
    path('pokoje/<int:pk>/', views.room_detail, name='room_detail'),
    path('rezervace/', views.reservation_list, name='reservation_list'),
    path('rezervace/novy/', views.reservation_create, name='reservation_create'),
    path('rezervace/<int:pk>/', views.reservation_detail, name='reservation_detail'),
]
