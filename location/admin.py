from django.contrib import admin

from .models import Location


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ('latitude', 'longitude', 'address', 'created_at')
    list_display_links = ('address',)
    list_filter = ('created_at',)
    search_fields = ('address',)
