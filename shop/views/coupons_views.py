from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from ..serializers import ( CouponSerializer,
)
from ..permissions import IsStoreOwner
from ..models import (
    Store,Coupon,
)

class CouponListCreateView(APIView):
    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAuthenticated(), IsStoreOwner()]

    def post(self, request, storeId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            serializer = CouponSerializer(data=request.data, context={'view': self})
            if serializer.is_valid():
                serializer.save(store=store)
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def get(self, request, storeId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            coupons = Coupon.objects.filter(store_id=storeId).prefetch_related('products__product')
            return Response(CouponSerializer(coupons, many=True).data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class CouponDetailView(APIView):
    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAuthenticated(), IsStoreOwner()]

    def patch(self, request, storeId, couponId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
            if not couponId:
                return Response({"message": "Coupon ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            coupon = Coupon.objects.filter(id=couponId, store_id=storeId).first()
            if not coupon:
                return Response({"message": "Coupon not found"}, status=status.HTTP_404_NOT_FOUND)

            serializer = CouponSerializer(coupon, data=request.data, partial=True, context={'view': self})
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def delete(self, request, storeId, couponId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
            if not couponId:
                return Response({"message": "Coupon ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            coupon = Coupon.objects.filter(id=couponId, store_id=storeId).first()
            if not coupon:
                return Response({"message": "Coupon not found"}, status=status.HTTP_404_NOT_FOUND)

            coupon_data = CouponSerializer(coupon).data
            coupon.delete()
            return Response(coupon_data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def get(self, request, storeId, couponId):
        try:
            if not couponId:
                return Response({"message": "Coupon ID is required"}, status=status.HTTP_400_BAD_REQUEST)
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            coupon = Coupon.objects.filter(id=couponId, store_id=storeId).prefetch_related('products__product').first()
            if not coupon:
                return Response({"message": "Coupon not found"}, status=status.HTTP_404_NOT_FOUND)

            return Response(CouponSerializer(coupon).data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )