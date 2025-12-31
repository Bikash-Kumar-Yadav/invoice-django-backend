from django.urls import path
from . import views

urlpatterns = [
    path('create-customer/', views.create_customer, name='create_customer'),
    path('customers/', views.get_customers, name='get_customers'),
    path('update-customer/<int:customer_id>/', views.update_customer, name='update_customer'),
    path('delete-customer/<int:customer_id>/', views.delete_customer, name='delete_customer'),
    path('create-invoice/', views.create_invoice, name='create_invoice'),
    path('invoices/', views.get_invoices, name='get_invoices'),
    path('update-invoice/<int:invoice_id>/', views.update_invoice, name='update_invoice'),
    path('delete-invoice/<int:invoice_id>/', views.delete_invoice, name='delete_invoice'),
]