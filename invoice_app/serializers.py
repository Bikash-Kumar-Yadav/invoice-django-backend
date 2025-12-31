from rest_framework import serializers
from decimal import Decimal
from .models import Customer, Invoice, InvoiceItem


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = '__all__'  
        read_only_fields = ['user']  

    def create(self, validated_data):
        user = self.context['request'].user
        return Customer.objects.create(user=user, **validated_data)  

class InvoiceItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = InvoiceItem
        fields = '__all__'
        read_only_fields = ['total_price', 'invoice']
        
class InvoiceSerializer(serializers.ModelSerializer):
    items = InvoiceItemSerializer(many=True)

    class Meta:
        model = Invoice
        fields = [
            'id',
            'customer',
            'invoice_number',
            'due_date',
            'subtotal',
            'tax',
            'total',
            'is_paid',
            'items',
        ]
        read_only_fields = ['owner', 'subtotal', 'tax', 'total', 'invoice_number']

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        user = self.context['request'].user

        invoice = Invoice.objects.create(owner=user, **validated_data)

        subtotal = Decimal('0.00')
        for item_data in items_data:
            item = InvoiceItem.objects.create(invoice=invoice, **item_data)
            subtotal += item.total_price

        invoice.subtotal = subtotal
        invoice.tax = subtotal * Decimal('0.13')
        invoice.total = invoice.subtotal + invoice.tax
        invoice.invoice_number = f"INV-{invoice.id:03d}"
        invoice.save()

        return invoice

    def update(self, instance, validated_data):
        items_data = validated_data.pop('items', [])
        
        # Update invoice fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        # Delete existing items
        instance.items.all().delete()
        
        # Create new items
        subtotal = Decimal('0.00')
        for item_data in items_data:
            item = InvoiceItem.objects.create(invoice=instance, **item_data)
            subtotal += item.total_price
        
        instance.subtotal = subtotal
        instance.tax = subtotal * Decimal('0.13')
        instance.total = instance.subtotal + instance.tax
        instance.save()
        
        return instance
