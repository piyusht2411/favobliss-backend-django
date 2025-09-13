from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status
from ..models import Store, Order, OrderItem, Variant, Location, LocationGroup
from ..serializers import OrderSerializer, OrderItemSerializer, InvoiceSerializer
from django.db import transaction
from django.core.validators import RegexValidator
from django.utils import timezone
import razorpay
import os
import hmac
import hashlib
import json
from ..utils import generate_order_number, generate_invoice_number

class OrderCreateView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, storeId):
        try:
            data = request.data
            serializer = OrderSerializer(data=data, context={'storeId': storeId})
            if not serializer.is_valid():
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"error": "Store not found"}, status=status.HTTP_404_NOT_FOUND)

            # Validate variants and stock
            order_items = data.get('orderItems', [])
            variant_ids = [item['variantId'] for item in order_items]
            variants = Variant.objects.filter(id__in=variant_ids)
            if variants.count() != len(variant_ids):
                return Response({"error": "Some variants not found"}, status=status.HTTP_400_BAD_REQUEST)

            for item in order_items:
                variant = variants.filter(id=item['variantId']).first()
                if not variant or variant.stock < item['quantity']:
                    return Response(
                        {"error": f"Insufficient stock for variant {item['variantId']}"},
                        status=status.HTTP_400_BAD_REQUEST
                    )

            # Validate GST number if provided
            if data.get('gstNumber'):
                gst_regex = r'^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$'
                if not RegexValidator(gst_regex)(data['gstNumber']):
                    return Response({"error": "Invalid GST number format"}, status=status.HTTP_400_BAD_REQUEST)

            # Determine estimated delivery days
            estimated_delivery_days = 3
            if data.get('zipCode'):
                location = Location.objects.filter(pincode=data['zipCode'], store_id=storeId).select_related('location_group').first()
                if location and location.location_group:
                    estimated_delivery_days = location.location_group.delivery_days

            # Generate order and invoice numbers
            order_number = generate_order_number()
            invoice_number = generate_invoice_number()

            # Create order
            with transaction.atomic():
                order_data = serializer.validated_data
                order_data['orderNumber'] = order_number
                order_data['invoiceNumber'] = invoice_number
                order_data['estimatedDeliveryDays'] = estimated_delivery_days
                order_data['status'] = 'PENDING'
                order = Order.objects.create(store_id=storeId, **order_data)

                # Create order items and update stock
                for item_data in order_items:
                    OrderItem.objects.create(
                        order=order,
                        variant_id=item_data['variantId'],
                        quantity=item_data['quantity'],
                        price=item_data['price'],
                        mrp=item_data['mrp'],
                        name=item_data['name']
                    )
                    Variant.objects.filter(id=item_data['variantId']).update(
                        stock=Variant.objects.filter(id=item_data['variantId']).values('stock').first()['stock'] - item_data['quantity']
                    )

            return Response({"id": order.id, "orderNumber": order.orderNumber}, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({"error": f"Internal server error: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class OrderUpdateView(APIView):
    permission_classes = [AllowAny]

    def patch(self, request, storeId, orderId):
        try:
            status_value = request.data.get('status')
            valid_statuses = [
                'PENDING', 'PROCESSING', 'SHIPPED', 'OUTOFDELIVERY',
                'DELIVERED', 'CANCELLED', 'RETURNED', 'REFUNDED'
            ]
            if not status_value or status_value not in valid_statuses:
                return Response({"error": "Invalid status"}, status=status.HTTP_400_BAD_REQUEST)

            order = Order.objects.filter(id=orderId, store_id=storeId).select_related('store').prefetch_related('order_items__variant').first()
            if not order:
                return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)

            # Validate status transitions
            valid_transitions = {
                'PENDING': ['PROCESSING', 'CANCELLED'],
                'PROCESSING': ['SHIPPED', 'CANCELLED'],
                'SHIPPED': ['OUTOFDELIVERY', 'RETURNED'],
                'OUTOFDELIVERY': ['DELIVERED', 'RETURNED'],
                'DELIVERED': ['RETURNED'],
                'CANCELLED': [],
                'RETURNED': ['REFUNDED'],
                'REFUNDED': [],
            }
            if status_value not in valid_transitions[order.status]:
                return Response(
                    {"error": f"Cannot transition from {order.status} to {status_value}"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Restore stock if cancelling
            if status_value == 'CANCELLED' and order.status != 'CANCELLED':
                with transaction.atomic():
                    for order_item in order.order_items.all():
                        Variant.objects.filter(id=order_item.variant_id).update(
                            stock=Variant.objects.filter(id=order_item.variant_id).values('stock').first()['stock'] + order_item.quantity
                        )

            # Update order
            order.status = status_value
            order.is_completed = status_value in ['DELIVERED', 'REFUNDED']
            order.save()

            return Response({"success": True, "status": order.status}, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": f"Internal server error: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class OrderGetView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, storeId, orderId):
        try:
            order = Order.objects.filter(id=orderId, store_id=storeId).select_related('store').prefetch_related(
                'order_items__variant__product', 'order_items__variant__variant_prices'
            ).first()
            if not order:
                return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)

            serializer = OrderSerializer(order)
            enriched_order = {
                **serializer.data,
                'status': order.status or 'PENDING',
                'estimatedDeliveryDays': order.estimated_delivery_days or None,
                'orderNumber': order.order_number or 'Pending',
            }
            return Response(enriched_order, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": f"Internal server error: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class OrderCancelView(APIView):
    permission_classes = [AllowAny]

    def patch(self, request, storeId, orderId):
        try:
            order = Order.objects.filter(id=orderId, store_id=storeId).prefetch_related('order_items__variant').first()
            if not order:
                return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)

            if order.status in ['SHIPPED', 'DELIVERED', 'CANCELLED']:
                return Response({"error": "Order cannot be canceled"}, status=status.HTTP_400_BAD_REQUEST)

            with transaction.atomic():
                order.status = 'CANCELLED'
                order.is_completed = False
                order.save()

                for order_item in order.order_items.all():
                    Variant.objects.filter(id=order_item.variant_id).update(
                        stock=Variant.objects.filter(id=order_item.variant_id).values('stock').first()['stock'] + order_item.quantity
                    )

            return Response({"success": True}, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": f"Internal server error: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class CustomerOrdersView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, storeId, customerId):
        try:
            orders = Order.objects.filter(customer_id=customerId, store_id=storeId).select_related('store').prefetch_related(
                'order_items__variant'
            ).order_by('-created_at')
            serializer = OrderSerializer(orders, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": f"Internal server error: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class OrderInvoiceView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, storeId, orderId):
        try:
            order = Order.objects.filter(id=orderId, store_id=storeId).select_related('store').prefetch_related(
                'order_items__variant__product', 'order_items__variant__variant_prices'
            ).first()
            if not order:
                return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)

            serializer = InvoiceSerializer(order)
            return Response(serializer.data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": f"Internal server error: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class CheckoutView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, storeId):
        try:
            data = request.data
            products = data.get('products', [])
            order_id = data.get('orderId')
            discount = data.get('discount', 0)

            if not products or not order_id:
                return Response({"error": "Products and order ID are required"}, status=status.HTTP_400_BAD_REQUEST)

            variant_ids = [p['id'] for p in products]
            variants = Variant.objects.filter(id__in=variant_ids).select_related('product', 'size', 'color')
            if variants.count() != len(variant_ids):
                return Response({"error": "Some variants not found"}, status=status.HTTP_400_BAD_REQUEST)

            for product in products:
                variant = variants.filter(id=product['id']).first()
                if not variant or variant.stock < product['quantity']:
                    return Response(
                        {"error": f"Insufficient stock for variant {product['id']}"},
                        status=status.HTTP_400_BAD_REQUEST
                    )

            line_items = [
                {
                    'quantity': p['quantity'],
                    'amount': p['price'] * 100,  # Convert to paise
                    'name': f"{v.name} ({v.size.value if v.size else ''}, {v.color.name if v.color else ''})"
                }
                for p, v in [(p, variants.filter(id=p['id']).first()) for p in products]
            ]
            total_amount = sum(item['amount'] * item['quantity'] for item in line_items)
            if total_amount <= 0:
                return Response({"error": "Total amount must be greater than zero"}, status=status.HTTP_400_BAD_REQUEST)

            discounted_amount = max(0, total_amount - discount * 100)

            razorpay_client = razorpay.Client(auth=(os.getenv('RAZORPAY_KEY_ID'), os.getenv('RAZORPAY_KEY_SECRET')))
            razor_checkout = razorpay_client.order.create({
                'amount': discounted_amount,
                'currency': 'INR',
                'receipt': order_id,
                'notes': {
                    'id': order_id,
                    'locationIds': json.dumps([p.get('locationId') for p in products]),
                    'discount': str(discount),
                }
            })

            return Response({
                'orderId': razor_checkout['id'],
                'amount': discounted_amount,
                'currency': 'INR',
                'key': os.getenv('RAZORPAY_KEY_ID'),
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": f"Internal server error: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class WebhookView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            body = request.body.decode('utf-8')
            signature = request.headers.get('x-razorpay-signature')
            expected_signature = hmac.new(
                os.getenv('RAZORPAY_WEBHOOK_SECRET').encode('utf-8'),
                body.encode('utf-8'),
                hashlib.sha256
            ).hexdigest()

            if signature != expected_signature:
                return Response({"error": "Invalid webhook signature"}, status=status.HTTP_400_BAD_REQUEST)

            event = json.loads(body)
            if event['event'] != 'order.paid':
                return Response(status=status.HTTP_200_OK)

            payment = event['payload']['payment']['entity']
            order_id = payment['notes'].get('id')
            if not order_id:
                return Response({"error": "Order ID not found in webhook"}, status=status.HTTP_400_BAD_REQUEST)

            order = Order.objects.filter(id=order_id).select_related('store').prefetch_related('order_items__variant').first()
            if not order:
                return Response({"error": f"Order not found: {order_id}"}, status=status.HTTP_404_NOT_FOUND)
            if order.is_paid:
                return Response(status=status.HTTP_200_OK)

            address_string = ""
            if payment['notes'].get('address'):
                try:
                    address = json.loads(payment['notes']['address'])
                    address_string = ", ".join(filter(None, [
                        address.get('address', ''),
                        address.get('landmark', ''),
                        address.get('town', ''),
                        address.get('district', ''),
                        address.get('state', ''),
                        address.get('zipCode', '')
                    ]))
                except json.JSONDecodeError:
                    address_string = ""

            with transaction.atomic():
                order.is_paid = True
                order.is_completed = True
                order.address = address_string or "No address provided"
                order.phone = payment.get('contact', 'No phone provided')
                order.save()

                for order_item in order.order_items.all():
                    variant = Variant.objects.filter(id=order_item.variant_id).first()
                    if variant:
                        Variant.objects.filter(id=order_item.variant_id).update(
                            stock=max(0, variant.stock - order_item.quantity)
                        )

            return Response(status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": f"Internal server error: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)