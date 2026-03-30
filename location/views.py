from django.shortcuts import render
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

import requests
from user_agents import parse as parse_user_agent

from .models import Location
from .serializers import LocationInputSerializer, LocationOutputSerializer


def home_view(request):
    return render(request, 'location/home.html')


def _get_device_info(request):
    """Return a user-friendly device name and raw user agent."""

    user_agent = request.META.get('HTTP_USER_AGENT', '')
    if not user_agent:
        return '', ''

    parsed = parse_user_agent(user_agent)

    if parsed.is_mobile:
        device_name = f"{parsed.device.family} (mobile)"
    elif parsed.is_tablet:
        device_name = f"{parsed.device.family} (tablet)"
    elif parsed.is_pc:
        device_name = f"{parsed.device.family} (desktop)"
    elif parsed.is_bot:
        device_name = f"{parsed.device.family} (bot)"
    else:
        device_name = parsed.device.family or 'Unknown device'

    return device_name, user_agent


def _get_recommendations(latitude: float, longitude: float) -> dict:
    """Return curated destination recommendations based on approximate location."""

    # Simple region detection based on longitude.
    if longitude < -30:
        region = 'americas'
    elif longitude < 60:
        region = 'europe'
    elif longitude < 160:
        region = 'asia'
    else:
        region = 'oceania'

    # Base set of destinations (fallback)
    destinations = {
        'americas': {
            'top': [
                {
                    'title': 'Banff, Canada',
                    'subtitle': 'Turquoise lakes and towering peaks.',
                    'image': 'https://images.unsplash.com/photo-1526772662000-3f88f10405ff?auto=format&fit=crop&w=1600&q=70',
                },
                {
                    'title': 'Rio de Janeiro, Brazil',
                    'subtitle': 'Vibrant beaches and iconic skyline.',
                    'image': 'https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=1600&q=70',
                },
                {
                    'title': 'New York City, USA',
                    'subtitle': 'The city that never sleeps.',
                    'image': 'https://images.unsplash.com/photo-1494783367193-149034c05e8f?auto=format&fit=crop&w=1600&q=70',
                },
            ],
            'must_visit': [
                {
                    'title': 'Grand Canyon',
                    'subtitle': 'A natural wonder carved by time.',
                    'image': 'https://images.unsplash.com/photo-1518659526055-1f1d40a02a72?auto=format&fit=crop&w=1600&q=70',
                },
                {
                    'title': 'Machu Picchu, Peru',
                    'subtitle': 'Ancient ruins among the clouds.',
                    'image': 'https://images.unsplash.com/photo-1526481280698-8c6b2be10ce9?auto=format&fit=crop&w=1600&q=70',
                },
            ],
            'inspiration': [
                {
                    'title': 'Sunset Over the Desert',
                    'image': 'https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=1400&q=70',
                },
                {
                    'title': 'Coastal Cliff Views',
                    'image': 'https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=1400&q=70',
                },
            ],
            'markers': ['banff', 'rio'],
        },
        'europe': {
            'top': [
                {
                    'title': 'Santorini, Greece',
                    'subtitle': 'Sunset views over the caldera.',
                    'image': 'https://images.unsplash.com/photo-1493558103817-58b2924bce98?auto=format&fit=crop&w=1600&q=70',
                },
                {
                    'title': 'Paris, France',
                    'subtitle': 'Charming streets and art-filled museums.',
                    'image': 'https://images.unsplash.com/photo-1494972688394-4cc796f9e4c2?auto=format&fit=crop&w=1600&q=70',
                },
                {
                    'title': 'Prague, Czechia',
                    'subtitle': 'Fairytale architecture and cobblestone lanes.',
                    'image': 'https://images.unsplash.com/photo-1526263697-4848dafff971?auto=format&fit=crop&w=1600&q=70',
                },
            ],
            'must_visit': [
                {
                    'title': 'Amalfi Coast, Italy',
                    'subtitle': 'Cliffside villages and sparkling seas.',
                    'image': 'https://images.unsplash.com/photo-1512453979798-5ea266f8880c?auto=format&fit=crop&w=1600&q=70',
                },
                {
                    'title': 'Icelandic Waterfalls',
                    'subtitle': 'Majestic cascades in a rugged landscape.',
                    'image': 'https://images.unsplash.com/photo-1516110833967-0b5710a6e7bf?auto=format&fit=crop&w=1600&q=70',
                },
            ],
            'inspiration': [
                {
                    'title': 'Northern Lights',
                    'image': 'https://images.unsplash.com/photo-1520880867055-1e30d1cb001c?auto=format&fit=crop&w=1400&q=70',
                },
                {
                    'title': 'Historic Castles',
                    'image': 'https://images.unsplash.com/photo-1501594907352-04cda38ebc29?auto=format&fit=crop&w=1400&q=70',
                },
            ],
            'markers': ['santorini'],
        },
        'asia': {
            'top': [
                {
                    'title': 'Kyoto, Japan',
                    'subtitle': 'Ancient temples and tranquil gardens.',
                    'image': 'https://images.unsplash.com/photo-1526465537167-5131066ba589?auto=format&fit=crop&w=1600&q=70',
                },
                {
                    'title': 'Bali, Indonesia',
                    'subtitle': 'Lush rice terraces and golden beaches.',
                    'image': 'https://images.unsplash.com/photo-1501785888041-af3ef285b470?auto=format&fit=crop&w=1600&q=70',
                },
                {
                    'title': 'Dubai, UAE',
                    'subtitle': 'Skyline views and desert luxe.',
                    'image': 'https://images.unsplash.com/photo-1524504388940-b1c1722653e1?auto=format&fit=crop&w=1600&q=70',
                },
            ],
            'must_visit': [
                {
                    'title': 'Halong Bay, Vietnam',
                    'subtitle': 'Limestone karsts in emerald waters.',
                    'image': 'https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=1600&q=70',
                },
                {
                    'title': 'Great Wall, China',
                    'subtitle': 'A journey along the ancient ramparts.',
                    'image': 'https://images.unsplash.com/photo-1526403225-3a30e26f2c6f?auto=format&fit=crop&w=1600&q=70',
                },
            ],
            'inspiration': [
                {
                    'title': 'Cherry Blossoms',
                    'image': 'https://images.unsplash.com/photo-1526481280698-8c6b2be10ce9?auto=format&fit=crop&w=1400&q=70',
                },
                {
                    'title': 'Temple Silence',
                    'image': 'https://images.unsplash.com/photo-1512453979798-5ea266f8880c?auto=format&fit=crop&w=1400&q=70',
                },
            ],
            'markers': ['kyoto'],
        },
        'oceania': {
            'top': [
                {
                    'title': 'Sydney, Australia',
                    'subtitle': 'Harborside views and iconic architecture.',
                    'image': 'https://images.unsplash.com/photo-1506976785307-8732e854ad38?auto=format&fit=crop&w=1600&q=70',
                },
                {
                    'title': 'Queenstown, New Zealand',
                    'subtitle': 'Adventure town surrounded by mountains.',
                    'image': 'https://images.unsplash.com/photo-1517685352821-92cf88aee5a5?auto=format&fit=crop&w=1600&q=70',
                },
                {
                    'title': 'Bora Bora',
                    'subtitle': 'Crystal lagoons and overwater bungalows.',
                    'image': 'https://images.unsplash.com/photo-1501785888041-af3ef285b470?auto=format&fit=crop&w=1600&q=70',
                },
            ],
            'must_visit': [
                {
                    'title': 'Great Barrier Reef',
                    'subtitle': 'Underwater wonderland of color and life.',
                    'image': 'https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=1600&q=70',
                },
                {
                    'title': 'Milford Sound',
                    'subtitle': 'Fiords carved by glaciers.',
                    'image': 'https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=1600&q=70',
                },
            ],
            'inspiration': [
                {
                    'title': 'Coastal Drive',
                    'image': 'https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=1400&q=70',
                },
                {
                    'title': 'Rainforest Escapes',
                    'image': 'https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=1400&q=70',
                },
            ],
            'markers': ['capetown'],
        },
    }

    return destinations.get(region, destinations['americas'])


class LocationCreateAPIView(APIView):
    """Accepts latitude/longitude and returns a reverse-geocoded address."""

    def post(self, request):
        serializer = LocationInputSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        latitude = serializer.validated_data['latitude']
        longitude = serializer.validated_data['longitude']
        device_name, user_agent = _get_device_info(request)

        try:
            response = requests.get(
                'https://nominatim.openstreetmap.org/reverse',
                params={'format': 'jsonv2', 'lat': latitude, 'lon': longitude},
                headers={'User-Agent': 'DjangoLocationApp/1.0 (+https://example.com)'},
                timeout=10,
            )
            response.raise_for_status()
            data = response.json()
            address = data.get('display_name') or 'Unknown address'
        except requests.RequestException as exc:
            return Response(
                {'detail': 'Failed to fetch address from OpenStreetMap.', 'error': str(exc)},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        location = Location.objects.create(
            latitude=latitude,
            longitude=longitude,
            address=address,
            device=device_name,
            user_agent=user_agent,
        )

        output = LocationOutputSerializer(
            {
                'latitude': float(location.latitude),
                'longitude': float(location.longitude),
                'address': location.address,
                'device': location.device,
                'user_agent': location.user_agent,
            }
        )

        recommendations = _get_recommendations(latitude, longitude)
        response_data = output.data
        response_data['recommendations'] = recommendations

        return Response(response_data)
