from django.shortcuts import render

# Create your views here.

from django.http import JsonResponse

def status(_request):
    return JsonResponse({'app': 'stablecoin', 'status': 'ok'})
