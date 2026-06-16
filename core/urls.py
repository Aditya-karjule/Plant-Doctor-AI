from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('diagnose/', views.diagnose, name='diagnose'),
]