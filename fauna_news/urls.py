
from django.contrib import admin
from django.urls import path
from scraper import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/articles/', views.articles_api, name='articles_api'),
    path('api/mentions/', views.mentions_api, name='mentions_api'),
]
