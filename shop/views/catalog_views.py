from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework import status
from ..serializers import BrandSerializer, CategorySerializer, SubCategorySerializer, ColorSerializer, SizeSerializer
from ..permissions import IsStoreOwner
from ..models import Store, Brand, Category, SubCategory, Product, Color, Size, Variant

class BrandListCreateView(APIView):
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

            serializer = BrandSerializer(data=request.data, context={'view': self})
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

            slug = request.query_params.get('slug')
            if slug:
                brand = Brand.objects.filter(store_id=storeId, slug=slug).first()
                if not brand:
                    return Response({"message": "Brand not found"}, status=status.HTTP_404_NOT_FOUND)
                return Response(BrandSerializer(brand).data, status=status.HTTP_200_OK)

            brands = Brand.objects.filter(store_id=storeId)
            return Response(BrandSerializer(brands, many=True).data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class BrandDetailView(APIView):
    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAuthenticated(), IsStoreOwner()]

    def patch(self, request, storeId, brandId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
            if not brandId:
                return Response({"message": "Brand ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            brand = Brand.objects.filter(id=brandId, store_id=storeId).first()
            if not brand:
                return Response({"message": "Brand does not exist"}, status=status.HTTP_404_NOT_FOUND)

            serializer = BrandSerializer(brand, data=request.data, partial=True, context={'view': self})
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def delete(self, request, storeId, brandId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
            if not brandId:
                return Response({"message": "Brand ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            brand = Brand.objects.filter(id=brandId, store_id=storeId).first()
            if not brand:
                return Response({"message": "Brand not found"}, status=status.HTTP_404_NOT_FOUND)

            if Product.objects.filter(brand_id=brandId, store_id=storeId).exists():
                return Response(
                    {"message": "Cannot delete brand because it is used by one or more products"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            brand_data = BrandSerializer(brand).data
            brand.delete()
            return Response(brand_data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def get(self, request, storeId, brandId):
        try:
            if not brandId:
                return Response({"message": "Brand ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            brand = Brand.objects.filter(id=brandId).first()
            if not brand:
                return Response({"message": "Brand not found"}, status=status.HTTP_404_NOT_FOUND)

            return Response(BrandSerializer(brand).data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class CategoryListCreateView(APIView):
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

            serializer = CategorySerializer(data=request.data, context={'view': self})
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

            slug = request.query_params.get('slug')
            if slug:
                category = Category.objects.filter(store_id=storeId, slug=slug).first()
                if not category:
                    return Response({"message": "Category not found"}, status=status.HTTP_404_NOT_FOUND)
                return Response(CategorySerializer(category).data, status=status.HTTP_200_OK)

            categories = Category.objects.filter(store_id=storeId)
            return Response(CategorySerializer(categories, many=True).data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class CategoryDetailView(APIView):
    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAuthenticated(), IsStoreOwner()]

    def patch(self, request, storeId, categoryId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
            if not categoryId:
                return Response({"message": "Category ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            category = Category.objects.filter(id=categoryId, store_id=storeId).first()
            if not category:
                return Response({"message": "Category not found"}, status=status.HTTP_404_NOT_FOUND)

            serializer = CategorySerializer(category, data=request.data, partial=True, context={'view': self})
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def delete(self, request, storeId, categoryId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
            if not categoryId:
                return Response({"message": "Category ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            category = Category.objects.filter(id=categoryId, store_id=storeId).first()
            if not category:
                return Response({"message": "Category not found"}, status=status.HTTP_404_NOT_FOUND)

            if Product.objects.filter(category_id=categoryId, store_id=storeId).exists():
                return Response(
                    {"message": "Cannot delete category with associated products"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            if SubCategory.objects.filter(category_id=categoryId, store_id=storeId).exists():
                return Response(
                    {"message": "Cannot delete category with associated subcategories"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            category_data = CategorySerializer(category).data
            category.delete()
            return Response(category_data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def get(self, request, storeId, categoryId):
        try:
            if not categoryId:
                return Response({"message": "Category ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            category = Category.objects.filter(id=categoryId).first()
            if not category:
                return Response({"message": "Category not found"}, status=status.HTTP_404_NOT_FOUND)

            return Response(CategorySerializer(category).data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class SubCategoryByCategoryView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, storeId, categoryId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
            if not categoryId:
                return Response({"message": "Category ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            category = Category.objects.filter(id=categoryId, store_id=storeId).first()
            if not category:
                return Response({"message": "Category not found"}, status=status.HTTP_404_NOT_FOUND)

            subcategories = SubCategory.objects.filter(category_id=categoryId, store_id=storeId, parent__isnull=True).prefetch_related('child_sub_categories')
            return Response(SubCategorySerializer(subcategories, many=True, context={'view': self}).data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class SubCategoryListCreateView(APIView):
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

            serializer = SubCategorySerializer(data=request.data, context={'view': self})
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

            slug = request.query_params.get('slug')
            if slug:
                subcategory = SubCategory.objects.filter(store_id=storeId, slug=slug).first()
                if not subcategory:
                    return Response({"message": "Subcategory not found"}, status=status.HTTP_404_NOT_FOUND)
                return Response(SubCategorySerializer(subcategory, context={'view': self}).data, status=status.HTTP_200_OK)

            subcategories = SubCategory.objects.filter(store_id=storeId, parent__isnull=True).prefetch_related('child_sub_categories')
            return Response(SubCategorySerializer(subcategories, many=True, context={'view': self}).data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class SubCategoryDetailView(APIView):
    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAuthenticated(), IsStoreOwner()]

    def patch(self, request, storeId, subCategoryId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
            if not subCategoryId:
                return Response({"message": "Subcategory ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            subcategory = SubCategory.objects.filter(id=subCategoryId, store_id=storeId).first()
            if not subcategory:
                return Response({"message": "Subcategory not found"}, status=status.HTTP_404_NOT_FOUND)

            serializer = SubCategorySerializer(subcategory, data=request.data, partial=True, context={'view': self})
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def delete(self, request, storeId, subCategoryId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
            if not subCategoryId:
                return Response({"message": "Subcategory ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            subcategory = SubCategory.objects.filter(id=subCategoryId, store_id=storeId).first()
            if not subcategory:
                return Response({"message": "Subcategory not found"}, status=status.HTTP_404_NOT_FOUND)

            if Product.objects.filter(sub_category_id=subCategoryId, store_id=storeId).exists():
                return Response(
                    {"message": "Cannot delete subcategory with associated products"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            if SubCategory.objects.filter(parent_id=subCategoryId, store_id=storeId).exists():
                return Response(
                    {"message": "Cannot delete subcategory with associated child subcategories"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            subcategory_data = SubCategorySerializer(subcategory, context={'view': self}).data
            subcategory.delete()
            return Response(subcategory_data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def get(self, request, storeId, subCategoryId):
        try:
            if not subCategoryId:
                return Response({"message": "Subcategory ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            subcategory = SubCategory.objects.filter(id=subCategoryId).first()
            if not subcategory:
                return Response({"message": "Subcategory not found"}, status=status.HTTP_404_NOT_FOUND)

            return Response(SubCategorySerializer(subcategory, context={'view': self}).data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class ColorListCreateView(APIView):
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

            serializer = ColorSerializer(data=request.data, context={'view': self})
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

            colors = Color.objects.filter(store_id=storeId)
            return Response(ColorSerializer(colors, many=True).data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class ColorDetailView(APIView):
    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAuthenticated(), IsStoreOwner()]

    def patch(self, request, storeId, colorId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
            if not colorId:
                return Response({"message": "Color ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            color = Color.objects.filter(id=colorId, store_id=storeId).first()
            if not color:
                return Response({"message": "Color not found"}, status=status.HTTP_404_NOT_FOUND)

            serializer = ColorSerializer(color, data=request.data, partial=True, context={'view': self})
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def delete(self, request, storeId, colorId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
            if not colorId:
                return Response({"message": "Color ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            color = Color.objects.filter(id=colorId, store_id=storeId).first()
            if not color:
                return Response({"message": "Color not found"}, status=status.HTTP_404_NOT_FOUND)

            if Variant.objects.filter(color_id=colorId, product__store_id=storeId).exists():
                return Response(
                    {"message": "Cannot delete color because it is used by one or more variants"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            color_data = ColorSerializer(color).data
            color.delete()
            return Response(color_data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def get(self, request, storeId, colorId):
        try:
            if not colorId:
                return Response({"message": "Color ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            color = Color.objects.filter(id=colorId).first()
            if not color:
                return Response({"message": "Color not found"}, status=status.HTTP_404_NOT_FOUND)

            return Response(ColorSerializer(color).data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class SizeListCreateView(APIView):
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

            serializer = SizeSerializer(data=request.data, context={'view': self})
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

            sizes = Size.objects.filter(store_id=storeId)
            return Response(SizeSerializer(sizes, many=True).data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class SizeDetailView(APIView):
    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAuthenticated(), IsStoreOwner()]

    def patch(self, request, storeId, sizeId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
            if not sizeId:
                return Response({"message": "Size ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            size = Size.objects.filter(id=sizeId, store_id=storeId).first()
            if not size:
                return Response({"message": "Size not found"}, status=status.HTTP_404_NOT_FOUND)

            serializer = SizeSerializer(size, data=request.data, partial=True, context={'view': self})
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def delete(self, request, storeId, sizeId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
            if not sizeId:
                return Response({"message": "Size ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            size = Size.objects.filter(id=sizeId, store_id=storeId).first()
            if not size:
                return Response({"message": "Size not found"}, status=status.HTTP_404_NOT_FOUND)

            if Variant.objects.filter(size_id=sizeId, product__store_id=storeId).exists():
                return Response(
                    {"message": "Cannot delete size because it is used by one or more variants"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            size_data = SizeSerializer(size).data
            size.delete()
            return Response(size_data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def get(self, request, storeId, sizeId):
        try:
            if not sizeId:
                return Response({"message": "Size ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            size = Size.objects.filter(id=sizeId).first()
            if not size:
                return Response({"message": "Size not found"}, status=status.HTTP_404_NOT_FOUND)

            return Response(SizeSerializer(size).data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )