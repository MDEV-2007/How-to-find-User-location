from django.urls import path

from . import views

app_name = 'location'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('location/', views.LocationCreateAPIView.as_view(), name='location_api'),
]
