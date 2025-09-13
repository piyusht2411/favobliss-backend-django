from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework import status
from ..serializers import SpecificationGroupSerializer, SpecificationFieldSerializer
from ..permissions import IsStoreOwner
from ..models import Store, SpecificationGroup, SpecificationField, VariantSpecification

class SpecificationGroupListCreateView(APIView):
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

            serializer = SpecificationGroupSerializer(data=request.data, context={'view': self})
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

            spec_groups = SpecificationGroup.objects.filter(store_id=storeId).order_by('-created_at')
            return Response(SpecificationGroupSerializer(spec_groups, many=True).data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class SpecificationGroupDetailView(APIView):
    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAuthenticated(), IsStoreOwner()]

    def patch(self, request, storeId, groupId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
            if not groupId:
                return Response({"message": "Group ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            spec_group = SpecificationGroup.objects.filter(id=groupId, store_id=storeId).first()
            if not spec_group:
                return Response({"message": "Specification group not found"}, status=status.HTTP_404_NOT_FOUND)

            serializer = SpecificationGroupSerializer(spec_group, data=request.data, partial=True, context={'view': self})
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def delete(self, request, storeId, groupId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
            if not groupId:
                return Response({"message": "Group ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            spec_group = SpecificationGroup.objects.filter(id=groupId, store_id=storeId).first()
            if not spec_group:
                return Response({"message": "Specification group not found"}, status=status.HTTP_404_NOT_FOUND)

            if SpecificationField.objects.filter(group_id=groupId).exists():
                return Response(
                    {"message": "Cannot delete specification group with associated specification fields"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            spec_group_data = SpecificationGroupSerializer(spec_group).data
            spec_group.delete()
            return Response(spec_group_data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def get(self, request, storeId, groupId):
        try:
            if not groupId:
                return Response({"message": "Group ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            spec_group = SpecificationGroup.objects.filter(id=groupId).first()
            if not spec_group:
                return Response({"message": "Specification group not found"}, status=status.HTTP_404_NOT_FOUND)

            return Response(SpecificationGroupSerializer(spec_group).data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class SpecificationFieldListCreateView(APIView):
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

            serializer = SpecificationFieldSerializer(data=request.data, context={'view': self, 'request': request})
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

            spec_fields = SpecificationField.objects.filter(store_id=storeId).select_related('group').order_by('-created_at')
            return Response(SpecificationFieldSerializer(spec_fields, many=True).data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class SpecificationFieldDetailView(APIView):
    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAuthenticated(), IsStoreOwner()]

    def patch(self, request, storeId, fieldId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
            if not fieldId:
                return Response({"message": "Field ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            spec_field = SpecificationField.objects.filter(id=fieldId, store_id=storeId).first()
            if not spec_field:
                return Response({"message": "Specification field not found"}, status=status.HTTP_404_NOT_FOUND)

            serializer = SpecificationFieldSerializer(spec_field, data=request.data, partial=True, context={'view': self, 'request': request})
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def delete(self, request, storeId, fieldId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
            if not fieldId:
                return Response({"message": "Field ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            spec_field = SpecificationField.objects.filter(id=fieldId, store_id=storeId).first()
            if not spec_field:
                return Response({"message": "Specification field not found"}, status=status.HTTP_404_NOT_FOUND)

            if VariantSpecification.objects.filter(specification_field_id=fieldId).exists():
                return Response(
                    {"message": "Cannot delete specification field because it is used by one or more variant specifications"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            spec_field_data = SpecificationFieldSerializer(spec_field).data
            spec_field.delete()
            return Response(spec_field_data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def get(self, request, storeId, fieldId):
        try:
            if not fieldId:
                return Response({"message": "Field ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            spec_field = SpecificationField.objects.filter(id=fieldId).select_related('group').first()
            if not spec_field:
                return Response({"message": "Specification field not found"}, status=status.HTTP_404_NOT_FOUND)

            return Response(SpecificationFieldSerializer(spec_field).data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )