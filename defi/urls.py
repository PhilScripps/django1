"""
URL configuration for defi project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse

def healthcheck(_request):
    return JsonResponse({"status": "ok"})

urlpatterns = [
    path("", healthcheck, name="healthcheck"),
    path('admin/', admin.site.urls),
    path('lending/', include('lending.urls')),
    path('dex/', include('dex.urls')),
    path('liquidity/', include('liquidity.urls')),
    path('aggregator/', include('aggregator.urls')),
    path('stablecoin/', include('stablecoin.urls')),
    path('derivatives/', include('derivatives.urls')),
    path('governance/', include('governance.urls')),
]
