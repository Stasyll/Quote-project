from django.urls import path
from . import views

app_name = 'quotes'

urlpatterns = [
    path('', views.random_quote, name='random_quote'),
    path('add/', views.add_quote, name='add_quote'),
    path('popular/', views.popular_quotes, name='popular_quotes'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('like/<int:quote_id>/', views.like_quote, name='like_quote'),
    path('dislike/<int:quote_id>/', views.dislike_quote, name='dislike_quote'),
]