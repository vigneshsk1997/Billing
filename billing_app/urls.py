from django.urls import path
from . import views

urlpatterns = [
    path('', views.billing_page, name='billing_page'),
    path('billing/', views.billing_page, name='billing_page_2'), 
    
   
]



