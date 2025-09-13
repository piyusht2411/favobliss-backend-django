from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework import status
from ..serializers import LocationSerializer, LocationGroupSerializer
from ..permissions import IsStoreOwner
from ..models import Store, Location, LocationGroup, VariantPrice

class LocationListCreateView(APIView):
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

            serializer = LocationSerializer(data=request.data, context={'view': self})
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

            pincode = request.query_params.get('pincode')
            if pincode:
                location = Location.objects.filter(store_id=storeId, pincode=pincode).first()
                if not location:
                    return Response({"message": "Location not found"}, status=status.HTTP_404_NOT_FOUND)
                return Response(LocationSerializer(location).data, status=status.HTTP_200_OK)

            locations = Location.objects.filter(store_id=storeId)
            return Response(LocationSerializer(locations, many=True).data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class LocationDetailView(APIView):
    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAuthenticated(), IsStoreOwner()]

    def patch(self, request, storeId, locationId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
            if not locationId:
                return Response({"message": "Location ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            location = Location.objects.filter(id=locationId, store_id=storeId).first()
            if not location:
                return Response({"message": "Location not found"}, status=status.HTTP_404_NOT_FOUND)

            serializer = LocationSerializer(location, data=request.data, partial=True, context={'view': self})
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def delete(self, request, storeId, locationId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
            if not locationId:
                return Response({"message": "Location ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            location = Location.objects.filter(id=locationId, store_id=storeId).first()
            if not location:
                return Response({"message": "Location not found"}, status=status.HTTP_404_NOT_FOUND)

            if LocationGroup.objects.filter(locations__id=locationId).exists():
                return Response(
                    {"message": "Cannot delete location because it is used by one or more location groups"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            location_data = LocationSerializer(location).data
            location.delete()
            return Response(location_data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def get(self, request, storeId, locationId):
        try:
            if not locationId:
                return Response({"message": "Location ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            location = Location.objects.filter(id=locationId).first()
            if not location:
                return Response({"message": "Location not found"}, status=status.HTTP_404_NOT_FOUND)

            return Response(LocationSerializer(location).data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class LocationGroupListCreateView(APIView):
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

            serializer = LocationGroupSerializer(data=request.data, context={'view': self})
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

            name = request.query_params.get('name')
            if name:
                location_group = LocationGroup.objects.filter(store_id=storeId, name=name).prefetch_related('locations').first()
                if not location_group:
                    return Response({"message": "Location group not found"}, status=status.HTTP_404_NOT_FOUND)
                return Response(LocationGroupSerializer(location_group).data, status=status.HTTP_200_OK)

            location_groups = LocationGroup.objects.filter(store_id=storeId).prefetch_related('locations')
            return Response(LocationGroupSerializer(location_groups, many=True).data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class LocationGroupDetailView(APIView):
    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAuthenticated(), IsStoreOwner()]

    def patch(self, request, storeId, locationGroupId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
            if not locationGroupId:
                return Response({"message": "Location Group ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            location_group = LocationGroup.objects.filter(id=locationGroupId, store_id=storeId).first()
            if not location_group:
                return Response({"message": "Location group not found"}, status=status.HTTP_404_NOT_FOUND)

            serializer = LocationGroupSerializer(location_group, data=request.data, partial=True, context={'view': self})
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def delete(self, request, storeId, locationGroupId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
            if not locationGroupId:
                return Response({"message": "Location Group ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            location_group = LocationGroup.objects.filter(id=locationGroupId, store_id=storeId).first()
            if not location_group:
                return Response({"message": "Location group not found"}, status=status.HTTP_404_NOT_FOUND)

            if VariantPrice.objects.filter(location_group_id=locationGroupId).exists():
                return Response(
                    {"message": "Cannot delete location group because it is used by one or more variant prices"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            location_group_data = LocationGroupSerializer(location_group).data
            location_group.delete()
            return Response(location_group_data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def get(self, request, storeId, locationGroupId):
        try:
            if not locationGroupId:
                return Response({"message": "Location Group ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            location_group = LocationGroup.objects.filter(id=locationGroupId).prefetch_related('locations').first()
            if not location_group:
                return Response({"message": "Location group not found"}, status=status.HTTP_404_NOT_FOUND)

            return Response(LocationGroupSerializer(location_group).data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )