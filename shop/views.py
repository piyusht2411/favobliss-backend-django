# from rest_framework import generics, status, viewsets
# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework.permissions import AllowAny, IsAuthenticated
# from rest_framework_simplejwt.views import TokenObtainPairView
# from .serializers import (
#     UserSerializer, CustomTokenObtainPairSerializer, StoreSerializer,
#     BrandSerializer, CategorySerializer, SubCategorySerializer,
#     ColorSerializer, CouponSerializer, SizeSerializer,
#     LocationSerializer, LocationGroupSerializer,
#     SpecificationGroupSerializer, SpecificationFieldSerializer,
#     ProductSerializer, ReviewSerializer
# )
# from django.contrib.auth import get_user_model
# from .permissions import IsStoreOwner
# from .models import (
#     Store, Brand, Category, SubCategory, Product, Color, Coupon, Size, Variant,
#     Location, LocationGroup, SpecificationGroup, SpecificationField, VariantSpecification,
#     Review, OrderItem, Order
# )
# import cloudinary.uploader
# import time
# from datetime import datetime, timedelta
# from django.db.models import Sum, Count, Avg, Q
# from django.utils import timezone
# from django.db.models.functions import Coalesce

# User = get_user_model()

# class UserSignupView(generics.CreateAPIView):
#     queryset = User.objects.all()
#     serializer_class = UserSerializer
#     permission_classes = [AllowAny]

#     def create(self, request, *args, **kwargs):
#         serializer = self.get_serializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
#         user = serializer.save()
#         return Response({
#             "user": UserSerializer(user, context=self.get_serializer_context()).data,
#             "message": "User created successfully"
#         }, status=status.HTTP_201_CREATED)

# class CustomTokenObtainPairView(TokenObtainPairView):
#     serializer_class = CustomTokenObtainPairSerializer

# class StoreViewSet(viewsets.ModelViewSet):
#     queryset = Store.objects.all()
#     serializer_class = StoreSerializer
#     permission_classes = [IsAuthenticated, IsStoreOwner]

#     def perform_create(self, serializer):
#         serializer.save(user=self.request.user)

#     def get_queryset(self):
#         return Store.objects.filter(user=self.request.user)

#     def list(self, request, *args, **kwargs):
#         return Response({"detail": "Method not allowed"}, status=status.HTTP_405_METHOD_NOT_ALLOWED)

# class ImageUploadView(APIView):
#     permission_classes = [IsAuthenticated]

#     def post(self, request, *args, **kwargs):
#         try:
#             file = request.FILES.get('image')
#             if not file:
#                 return Response({"message": "No file uploaded"}, status=status.HTTP_400_BAD_REQUEST)

#             allowed_types = ["image/jpeg", "image/png", "image/gif", "image/webp"]
#             if file.content_type not in allowed_types:
#                 return Response(
#                     {"message": "Invalid file type. Only JPEG, PNG, GIF, and WebP are allowed."},
#                     status=status.HTTP_400_BAD_REQUEST
#                 )

#             max_size = 5 * 1024 * 1024  # 5MB
#             if file.size > max_size:
#                 return Response(
#                     {"message": "File size exceeds 5MB limit."},
#                     status=status.HTTP_400_BAD_REQUEST
#                 )

#             public_id = f"{int(time.time())}-{file.name}"
#             result = cloudinary.uploader.upload(
#                 file,
#                 folder="product-images",
#                 public_id=public_id,
#                 resource_type="image"
#             )

#             return Response({"url": result['secure_url']}, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class VideoUploadView(APIView):
#     permission_classes = [IsAuthenticated]

#     def post(self, request, *args, **kwargs):
#         try:
#             file = request.FILES.get('video')
#             if not file:
#                 return Response({"message": "No video file provided"}, status=status.HTTP_400_BAD_REQUEST)

#             result = cloudinary.uploader.upload(
#                 file,
#                 resource_type="video",
#                 folder="product_videos",
#                 chunk_size=6000000,
#                 eager=[{"quality": "auto", "fetch_format": "auto"}],
#                 eager_async=True
#             )

#             return Response({"url": result['secure_url']}, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class BrandListCreateView(APIView):
#     def get_permissions(self):
#         if self.request.method == 'GET':
#             return [AllowAny()]
#         return [IsAuthenticated(), IsStoreOwner()]

#     def post(self, request, storeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             serializer = BrandSerializer(data=request.data, context={'view': self})
#             if serializer.is_valid():
#                 serializer.save(store=store)
#                 return Response(serializer.data, status=status.HTTP_201_CREATED)
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def get(self, request, storeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             slug = request.query_params.get('slug')
#             if slug:
#                 brand = Brand.objects.filter(store_id=storeId, slug=slug).first()
#                 if not brand:
#                     return Response({"message": "Brand not found"}, status=status.HTTP_404_NOT_FOUND)
#                 return Response(BrandSerializer(brand).data, status=status.HTTP_200_OK)

#             brands = Brand.objects.filter(store_id=storeId)
#             return Response(BrandSerializer(brands, many=True).data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class BrandDetailView(APIView):
#     def get_permissions(self):
#         if self.request.method == 'GET':
#             return [AllowAny()]
#         return [IsAuthenticated(), IsStoreOwner()]

#     def patch(self, request, storeId, brandId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
#             if not brandId:
#                 return Response({"message": "Brand ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             brand = Brand.objects.filter(id=brandId, store_id=storeId).first()
#             if not brand:
#                 return Response({"message": "Brand does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             serializer = BrandSerializer(brand, data=request.data, partial=True, context={'view': self})
#             if serializer.is_valid():
#                 serializer.save()
#                 return Response(serializer.data, status=status.HTTP_200_OK)
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def delete(self, request, storeId, brandId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
#             if not brandId:
#                 return Response({"message": "Brand ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             brand = Brand.objects.filter(id=brandId, store_id=storeId).first()
#             if not brand:
#                 return Response({"message": "Brand not found"}, status=status.HTTP_404_NOT_FOUND)

#             if Product.objects.filter(brand_id=brandId, store_id=storeId).exists():
#                 return Response(
#                     {"message": "Cannot delete brand because it is used by one or more products"},
#                     status=status.HTTP_400_BAD_REQUEST
#                 )

#             brand_data = BrandSerializer(brand).data
#             brand.delete()
#             return Response(brand_data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def get(self, request, storeId, brandId):
#         try:
#             if not brandId:
#                 return Response({"message": "Brand ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             brand = Brand.objects.filter(id=brandId).first()
#             if not brand:
#                 return Response({"message": "Brand not found"}, status=status.HTTP_404_NOT_FOUND)

#             return Response(BrandSerializer(brand).data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class CategoryListCreateView(APIView):
#     def get_permissions(self):
#         if self.request.method == 'GET':
#             return [AllowAny()]
#         return [IsAuthenticated(), IsStoreOwner()]

#     def post(self, request, storeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             serializer = CategorySerializer(data=request.data, context={'view': self})
#             if serializer.is_valid():
#                 serializer.save(store=store)
#                 return Response(serializer.data, status=status.HTTP_201_CREATED)
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def get(self, request, storeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             slug = request.query_params.get('slug')
#             if slug:
#                 category = Category.objects.filter(store_id=storeId, slug=slug).first()
#                 if not category:
#                     return Response({"message": "Category not found"}, status=status.HTTP_404_NOT_FOUND)
#                 return Response(CategorySerializer(category).data, status=status.HTTP_200_OK)

#             categories = Category.objects.filter(store_id=storeId)
#             return Response(CategorySerializer(categories, many=True).data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class CategoryDetailView(APIView):
#     def get_permissions(self):
#         if self.request.method == 'GET':
#             return [AllowAny()]
#         return [IsAuthenticated(), IsStoreOwner()]

#     def patch(self, request, storeId, categoryId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
#             if not categoryId:
#                 return Response({"message": "Category ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             category = Category.objects.filter(id=categoryId, store_id=storeId).first()
#             if not category:
#                 return Response({"message": "Category not found"}, status=status.HTTP_404_NOT_FOUND)

#             serializer = CategorySerializer(category, data=request.data, partial=True, context={'view': self})
#             if serializer.is_valid():
#                 serializer.save()
#                 return Response(serializer.data, status=status.HTTP_200_OK)
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def delete(self, request, storeId, categoryId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
#             if not categoryId:
#                 return Response({"message": "Category ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             category = Category.objects.filter(id=categoryId, store_id=storeId).first()
#             if not category:
#                 return Response({"message": "Category not found"}, status=status.HTTP_404_NOT_FOUND)

#             if Product.objects.filter(category_id=categoryId, store_id=storeId).exists():
#                 return Response(
#                     {"message": "Cannot delete category with associated products"},
#                     status=status.HTTP_400_BAD_REQUEST
#                 )
#             if SubCategory.objects.filter(category_id=categoryId, store_id=storeId).exists():
#                 return Response(
#                     {"message": "Cannot delete category with associated subcategories"},
#                     status=status.HTTP_400_BAD_REQUEST
#                 )

#             category_data = CategorySerializer(category).data
#             category.delete()
#             return Response(category_data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def get(self, request, storeId, categoryId):
#         try:
#             if not categoryId:
#                 return Response({"message": "Category ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             category = Category.objects.filter(id=categoryId).first()
#             if not category:
#                 return Response({"message": "Category not found"}, status=status.HTTP_404_NOT_FOUND)

#             return Response(CategorySerializer(category).data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class SubCategoryByCategoryView(APIView):
#     permission_classes = [AllowAny]

#     def get(self, request, storeId, categoryId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
#             if not categoryId:
#                 return Response({"message": "Category ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             category = Category.objects.filter(id=categoryId, store_id=storeId).first()
#             if not category:
#                 return Response({"message": "Category not found"}, status=status.HTTP_404_NOT_FOUND)

#             subcategories = SubCategory.objects.filter(category_id=categoryId, store_id=storeId, parent__isnull=True).prefetch_related('child_sub_categories')
#             return Response(SubCategorySerializer(subcategories, many=True, context={'view': self}).data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class SubCategoryListCreateView(APIView):
#     def get_permissions(self):
#         if self.request.method == 'GET':
#             return [AllowAny()]
#         return [IsAuthenticated(), IsStoreOwner()]

#     def post(self, request, storeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             serializer = SubCategorySerializer(data=request.data, context={'view': self})
#             if serializer.is_valid():
#                 serializer.save(store=store)
#                 return Response(serializer.data, status=status.HTTP_201_CREATED)
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def get(self, request, storeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             slug = request.query_params.get('slug')
#             if slug:
#                 subcategory = SubCategory.objects.filter(store_id=storeId, slug=slug).first()
#                 if not subcategory:
#                     return Response({"message": "Subcategory not found"}, status=status.HTTP_404_NOT_FOUND)
#                 return Response(SubCategorySerializer(subcategory, context={'view': self}).data, status=status.HTTP_200_OK)

#             subcategories = SubCategory.objects.filter(store_id=storeId, parent__isnull=True).prefetch_related('child_sub_categories')
#             return Response(SubCategorySerializer(subcategories, many=True, context={'view': self}).data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class SubCategoryDetailView(APIView):
#     def get_permissions(self):
#         if self.request.method == 'GET':
#             return [AllowAny()]
#         return [IsAuthenticated(), IsStoreOwner()]

#     def patch(self, request, storeId, subCategoryId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
#             if not subCategoryId:
#                 return Response({"message": "Subcategory ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             subcategory = SubCategory.objects.filter(id=subCategoryId, store_id=storeId).first()
#             if not subcategory:
#                 return Response({"message": "Subcategory not found"}, status=status.HTTP_404_NOT_FOUND)

#             serializer = SubCategorySerializer(subcategory, data=request.data, partial=True, context={'view': self})
#             if serializer.is_valid():
#                 serializer.save()
#                 return Response(serializer.data, status=status.HTTP_200_OK)
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def delete(self, request, storeId, subCategoryId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
#             if not subCategoryId:
#                 return Response({"message": "Subcategory ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             subcategory = SubCategory.objects.filter(id=subCategoryId, store_id=storeId).first()
#             if not subcategory:
#                 return Response({"message": "Subcategory not found"}, status=status.HTTP_404_NOT_FOUND)

#             if Product.objects.filter(sub_category_id=subCategoryId, store_id=storeId).exists():
#                 return Response(
#                     {"message": "Cannot delete subcategory with associated products"},
#                     status=status.HTTP_400_BAD_REQUEST
#                 )
#             if SubCategory.objects.filter(parent_id=subCategoryId, store_id=storeId).exists():
#                 return Response(
#                     {"message": "Cannot delete subcategory with associated child subcategories"},
#                     status=status.HTTP_400_BAD_REQUEST
#                 )

#             subcategory_data = SubCategorySerializer(subcategory, context={'view': self}).data
#             subcategory.delete()
#             return Response(subcategory_data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def get(self, request, storeId, subCategoryId):
#         try:
#             if not subCategoryId:
#                 return Response({"message": "Subcategory ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             subcategory = SubCategory.objects.filter(id=subCategoryId).first()
#             if not subcategory:
#                 return Response({"message": "Subcategory not found"}, status=status.HTTP_404_NOT_FOUND)

#             return Response(SubCategorySerializer(subcategory, context={'view': self}).data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class ColorListCreateView(APIView):
#     def get_permissions(self):
#         if self.request.method == 'GET':
#             return [AllowAny()]
#         return [IsAuthenticated(), IsStoreOwner()]

#     def post(self, request, storeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             serializer = ColorSerializer(data=request.data, context={'view': self})
#             if serializer.is_valid():
#                 serializer.save(store=store)
#                 return Response(serializer.data, status=status.HTTP_201_CREATED)
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def get(self, request, storeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             colors = Color.objects.filter(store_id=storeId)
#             return Response(ColorSerializer(colors, many=True).data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class ColorDetailView(APIView):
#     def get_permissions(self):
#         if self.request.method == 'GET':
#             return [AllowAny()]
#         return [IsAuthenticated(), IsStoreOwner()]

#     def patch(self, request, storeId, colorId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
#             if not colorId:
#                 return Response({"message": "Color ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             color = Color.objects.filter(id=colorId, store_id=storeId).first()
#             if not color:
#                 return Response({"message": "Color not found"}, status=status.HTTP_404_NOT_FOUND)

#             serializer = ColorSerializer(color, data=request.data, partial=True, context={'view': self})
#             if serializer.is_valid():
#                 serializer.save()
#                 return Response(serializer.data, status=status.HTTP_200_OK)
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def delete(self, request, storeId, colorId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
#             if not colorId:
#                 return Response({"message": "Color ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             color = Color.objects.filter(id=colorId, store_id=storeId).first()
#             if not color:
#                 return Response({"message": "Color not found"}, status=status.HTTP_404_NOT_FOUND)

#             if Variant.objects.filter(color_id=colorId, product__store_id=storeId).exists():
#                 return Response(
#                     {"message": "Cannot delete color because it is used by one or more variants"},
#                     status=status.HTTP_400_BAD_REQUEST
#                 )

#             color_data = ColorSerializer(color).data
#             color.delete()
#             return Response(color_data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def get(self, request, storeId, colorId):
#         try:
#             if not colorId:
#                 return Response({"message": "Color ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             color = Color.objects.filter(id=colorId).first()
#             if not color:
#                 return Response({"message": "Color not found"}, status=status.HTTP_404_NOT_FOUND)

#             return Response(ColorSerializer(color).data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class CouponListCreateView(APIView):
#     def get_permissions(self):
#         if self.request.method == 'GET':
#             return [AllowAny()]
#         return [IsAuthenticated(), IsStoreOwner()]

#     def post(self, request, storeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             serializer = CouponSerializer(data=request.data, context={'view': self})
#             if serializer.is_valid():
#                 serializer.save(store=store)
#                 return Response(serializer.data, status=status.HTTP_201_CREATED)
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def get(self, request, storeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             coupons = Coupon.objects.filter(store_id=storeId).prefetch_related('products__product')
#             return Response(CouponSerializer(coupons, many=True).data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class CouponDetailView(APIView):
#     def get_permissions(self):
#         if self.request.method == 'GET':
#             return [AllowAny()]
#         return [IsAuthenticated(), IsStoreOwner()]

#     def patch(self, request, storeId, couponId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
#             if not couponId:
#                 return Response({"message": "Coupon ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             coupon = Coupon.objects.filter(id=couponId, store_id=storeId).first()
#             if not coupon:
#                 return Response({"message": "Coupon not found"}, status=status.HTTP_404_NOT_FOUND)

#             serializer = CouponSerializer(coupon, data=request.data, partial=True, context={'view': self})
#             if serializer.is_valid():
#                 serializer.save()
#                 return Response(serializer.data, status=status.HTTP_200_OK)
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def delete(self, request, storeId, couponId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
#             if not couponId:
#                 return Response({"message": "Coupon ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             coupon = Coupon.objects.filter(id=couponId, store_id=storeId).first()
#             if not coupon:
#                 return Response({"message": "Coupon not found"}, status=status.HTTP_404_NOT_FOUND)

#             coupon_data = CouponSerializer(coupon).data
#             coupon.delete()
#             return Response(coupon_data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def get(self, request, storeId, couponId):
#         try:
#             if not couponId:
#                 return Response({"message": "Coupon ID is required"}, status=status.HTTP_400_BAD_REQUEST)
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             coupon = Coupon.objects.filter(id=couponId, store_id=storeId).prefetch_related('products__product').first()
#             if not coupon:
#                 return Response({"message": "Coupon not found"}, status=status.HTTP_404_NOT_FOUND)

#             return Response(CouponSerializer(coupon).data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class SizeListCreateView(APIView):
#     def get_permissions(self):
#         if self.request.method == 'GET':
#             return [AllowAny()]
#         return [IsAuthenticated(), IsStoreOwner()]

#     def post(self, request, storeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             serializer = SizeSerializer(data=request.data, context={'view': self})
#             if serializer.is_valid():
#                 serializer.save(store=store)
#                 return Response(serializer.data, status=status.HTTP_201_CREATED)
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def get(self, request, storeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             sizes = Size.objects.filter(store_id=storeId)
#             return Response(SizeSerializer(sizes, many=True).data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class SizeDetailView(APIView):
#     def get_permissions(self):
#         if self.request.method == 'GET':
#             return [AllowAny()]
#         return [IsAuthenticated(), IsStoreOwner()]

#     def patch(self, request, storeId, sizeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
#             if not sizeId:
#                 return Response({"message": "Size ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             size = Size.objects.filter(id=sizeId, store_id=storeId).first()
#             if not size:
#                 return Response({"message": "Size not found"}, status=status.HTTP_404_NOT_FOUND)

#             serializer = SizeSerializer(size, data=request.data, partial=True, context={'view': self})
#             if serializer.is_valid():
#                 serializer.save()
#                 return Response(serializer.data, status=status.HTTP_200_OK)
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def delete(self, request, storeId, sizeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
#             if not sizeId:
#                 return Response({"message": "Size ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             size = Size.objects.filter(id=sizeId, store_id=storeId).first()
#             if not size:
#                 return Response({"message": "Size not found"}, status=status.HTTP_404_NOT_FOUND)

#             if Variant.objects.filter(size_id=sizeId, product__store_id=storeId).exists():
#                 return Response(
#                     {"message": "Cannot delete size because it is used by one or more variants"},
#                     status=status.HTTP_400_BAD_REQUEST
#                 )

#             size_data = SizeSerializer(size).data
#             size.delete()
#             return Response(size_data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def get(self, request, storeId, sizeId):
#         try:
#             if not sizeId:
#                 return Response({"message": "Size ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             size = Size.objects.filter(id=sizeId).first()
#             if not size:
#                 return Response({"message": "Size not found"}, status=status.HTTP_404_NOT_FOUND)

#             return Response(SizeSerializer(size).data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class LocationListCreateView(APIView):
#     def get_permissions(self):
#         if self.request.method == 'GET':
#             return [AllowAny()]
#         return [IsAuthenticated(), IsStoreOwner()]

#     def post(self, request, storeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             serializer = LocationSerializer(data=request.data, context={'view': self})
#             if serializer.is_valid():
#                 serializer.save(store=store)
#                 return Response(serializer.data, status=status.HTTP_201_CREATED)
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def get(self, request, storeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             pincode = request.query_params.get('pincode')
#             if pincode:
#                 location = Location.objects.filter(store_id=storeId, pincode=pincode).first()
#                 if not location:
#                     return Response({"message": "Location not found"}, status=status.HTTP_404_NOT_FOUND)
#                 return Response(LocationSerializer(location).data, status=status.HTTP_200_OK)

#             locations = Location.objects.filter(store_id=storeId)
#             return Response(LocationSerializer(locations, many=True).data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class LocationDetailView(APIView):
#     def get_permissions(self):
#         if self.request.method == 'GET':
#             return [AllowAny()]
#         return [IsAuthenticated(), IsStoreOwner()]

#     def patch(self, request, storeId, locationId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
#             if not locationId:
#                 return Response({"message": "Location ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             location = Location.objects.filter(id=locationId, store_id=storeId).first()
#             if not location:
#                 return Response({"message": "Location not found"}, status=status.HTTP_404_NOT_FOUND)

#             serializer = LocationSerializer(location, data=request.data, partial=True, context={'view': self})
#             if serializer.is_valid():
#                 serializer.save()
#                 return Response(serializer.data, status=status.HTTP_200_OK)
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def delete(self, request, storeId, locationId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
#             if not locationId:
#                 return Response({"message": "Location ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             location = Location.objects.filter(id=locationId, store_id=storeId).first()
#             if not location:
#                 return Response({"message": "Location not found"}, status=status.HTTP_404_NOT_FOUND)

#             if LocationGroup.objects.filter(locations__id=locationId).exists():
#                 return Response(
#                     {"message": "Cannot delete location because it is used by one or more location groups"},
#                     status=status.HTTP_400_BAD_REQUEST
#                 )

#             location_data = LocationSerializer(location).data
#             location.delete()
#             return Response(location_data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def get(self, request, storeId, locationId):
#         try:
#             if not locationId:
#                 return Response({"message": "Location ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             location = Location.objects.filter(id=locationId).first()
#             if not location:
#                 return Response({"message": "Location not found"}, status=status.HTTP_404_NOT_FOUND)

#             return Response(LocationSerializer(location).data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class LocationGroupListCreateView(APIView):
#     def get_permissions(self):
#         if self.request.method == 'GET':
#             return [AllowAny()]
#         return [IsAuthenticated(), IsStoreOwner()]

#     def post(self, request, storeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             serializer = LocationGroupSerializer(data=request.data, context={'view': self})
#             if serializer.is_valid():
#                 serializer.save(store=store)
#                 return Response(serializer.data, status=status.HTTP_201_CREATED)
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def get(self, request, storeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             name = request.query_params.get('name')
#             if name:
#                 location_group = LocationGroup.objects.filter(store_id=storeId, name=name).prefetch_related('locations').first()
#                 if not location_group:
#                     return Response({"message": "Location group not found"}, status=status.HTTP_404_NOT_FOUND)
#                 return Response(LocationGroupSerializer(location_group).data, status=status.HTTP_200_OK)

#             location_groups = LocationGroup.objects.filter(store_id=storeId).prefetch_related('locations')
#             return Response(LocationGroupSerializer(location_groups, many=True).data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class LocationGroupDetailView(APIView):
#     def get_permissions(self):
#         if self.request.method == 'GET':
#             return [AllowAny()]
#         return [IsAuthenticated(), IsStoreOwner()]

#     def patch(self, request, storeId, locationGroupId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
#             if not locationGroupId:
#                 return Response({"message": "Location Group ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             location_group = LocationGroup.objects.filter(id=locationGroupId, store_id=storeId).first()
#             if not location_group:
#                 return Response({"message": "Location group not found"}, status=status.HTTP_404_NOT_FOUND)

#             serializer = LocationGroupSerializer(location_group, data=request.data, partial=True, context={'view': self})
#             if serializer.is_valid():
#                 serializer.save()
#                 return Response(serializer.data, status=status.HTTP_200_OK)
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def delete(self, request, storeId, locationGroupId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
#             if not locationGroupId:
#                 return Response({"message": "Location Group ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             location_group = LocationGroup.objects.filter(id=locationGroupId, store_id=storeId).first()
#             if not location_group:
#                 return Response({"message": "Location group not found"}, status=status.HTTP_404_NOT_FOUND)

#             if VariantPrice.objects.filter(location_group_id=locationGroupId).exists():
#                 return Response(
#                     {"message": "Cannot delete location group because it is used by one or more variant prices"},
#                     status=status.HTTP_400_BAD_REQUEST
#                 )

#             location_group_data = LocationGroupSerializer(location_group).data
#             location_group.delete()
#             return Response(location_group_data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def get(self, request, storeId, locationGroupId):
#         try:
#             if not locationGroupId:
#                 return Response({"message": "Location Group ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             location_group = LocationGroup.objects.filter(id=locationGroupId).prefetch_related('locations').first()
#             if not location_group:
#                 return Response({"message": "Location group not found"}, status=status.HTTP_404_NOT_FOUND)

#             return Response(LocationGroupSerializer(location_group).data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class SpecificationGroupListCreateView(APIView):
#     def get_permissions(self):
#         if self.request.method == 'GET':
#             return [AllowAny()]
#         return [IsAuthenticated(), IsStoreOwner()]

#     def post(self, request, storeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             serializer = SpecificationGroupSerializer(data=request.data, context={'view': self})
#             if serializer.is_valid():
#                 serializer.save(store=store)
#                 return Response(serializer.data, status=status.HTTP_201_CREATED)
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def get(self, request, storeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             spec_groups = SpecificationGroup.objects.filter(store_id=storeId).order_by('-created_at')
#             return Response(SpecificationGroupSerializer(spec_groups, many=True).data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class SpecificationGroupDetailView(APIView):
#     def get_permissions(self):
#         if self.request.method == 'GET':
#             return [AllowAny()]
#         return [IsAuthenticated(), IsStoreOwner()]

#     def patch(self, request, storeId, groupId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
#             if not groupId:
#                 return Response({"message": "Group ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             spec_group = SpecificationGroup.objects.filter(id=groupId, store_id=storeId).first()
#             if not spec_group:
#                 return Response({"message": "Specification group not found"}, status=status.HTTP_404_NOT_FOUND)

#             serializer = SpecificationGroupSerializer(spec_group, data=request.data, partial=True, context={'view': self})
#             if serializer.is_valid():
#                 serializer.save()
#                 return Response(serializer.data, status=status.HTTP_200_OK)
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def delete(self, request, storeId, groupId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
#             if not groupId:
#                 return Response({"message": "Group ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             spec_group = SpecificationGroup.objects.filter(id=groupId, store_id=storeId).first()
#             if not spec_group:
#                 return Response({"message": "Specification group not found"}, status=status.HTTP_404_NOT_FOUND)

#             if SpecificationField.objects.filter(group_id=groupId).exists():
#                 return Response(
#                     {"message": "Cannot delete specification group with associated specification fields"},
#                     status=status.HTTP_400_BAD_REQUEST
#                 )

#             spec_group_data = SpecificationGroupSerializer(spec_group).data
#             spec_group.delete()
#             return Response(spec_group_data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def get(self, request, storeId, groupId):
#         try:
#             if not groupId:
#                 return Response({"message": "Group ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             spec_group = SpecificationGroup.objects.filter(id=groupId).first()
#             if not spec_group:
#                 return Response({"message": "Specification group not found"}, status=status.HTTP_404_NOT_FOUND)

#             return Response(SpecificationGroupSerializer(spec_group).data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class SpecificationFieldListCreateView(APIView):
#     def get_permissions(self):
#         if self.request.method == 'GET':
#             return [AllowAny()]
#         return [IsAuthenticated(), IsStoreOwner()]

#     def post(self, request, storeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             serializer = SpecificationFieldSerializer(data=request.data, context={'view': self, 'request': request})
#             if serializer.is_valid():
#                 serializer.save(store=store)
#                 return Response(serializer.data, status=status.HTTP_201_CREATED)
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def get(self, request, storeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             spec_fields = SpecificationField.objects.filter(store_id=storeId).select_related('group').order_by('-created_at')
#             return Response(SpecificationFieldSerializer(spec_fields, many=True).data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class SpecificationFieldDetailView(APIView):
#     def get_permissions(self):
#         if self.request.method == 'GET':
#             return [AllowAny()]
#         return [IsAuthenticated(), IsStoreOwner()]

#     def patch(self, request, storeId, fieldId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
#             if not fieldId:
#                 return Response({"message": "Field ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             spec_field = SpecificationField.objects.filter(id=fieldId, store_id=storeId).first()
#             if not spec_field:
#                 return Response({"message": "Specification field not found"}, status=status.HTTP_404_NOT_FOUND)

#             serializer = SpecificationFieldSerializer(spec_field, data=request.data, partial=True, context={'view': self, 'request': request})
#             if serializer.is_valid():
#                 serializer.save()
#                 return Response(serializer.data, status=status.HTTP_200_OK)
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def delete(self, request, storeId, fieldId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
#             if not fieldId:
#                 return Response({"message": "Field ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             spec_field = SpecificationField.objects.filter(id=fieldId, store_id=storeId).first()
#             if not spec_field:
#                 return Response({"message": "Specification field not found"}, status=status.HTTP_404_NOT_FOUND)

#             if VariantSpecification.objects.filter(specification_field_id=fieldId).exists():
#                 return Response(
#                     {"message": "Cannot delete specification field because it is used by one or more variant specifications"},
#                     status=status.HTTP_400_BAD_REQUEST
#                 )

#             spec_field_data = SpecificationFieldSerializer(spec_field).data
#             spec_field.delete()
#             return Response(spec_field_data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def get(self, request, storeId, fieldId):
#         try:
#             if not fieldId:
#                 return Response({"message": "Field ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             spec_field = SpecificationField.objects.filter(id=fieldId).select_related('group').first()
#             if not spec_field:
#                 return Response({"message": "Specification field not found"}, status=status.HTTP_404_NOT_FOUND)

#             return Response(SpecificationFieldSerializer(spec_field).data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class ProductListCreateView(APIView):
#     def get_permissions(self):
#         if self.request.method == 'GET':
#             return [AllowAny()]
#         return [IsAuthenticated(), IsStoreOwner()]

#     def post(self, request, storeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             serializer = ProductSerializer(data=request.data, context={'view': self})
#             if serializer.is_valid():
#                 serializer.save(store=store)
#                 return Response(serializer.data, status=status.HTTP_201_CREATED)
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def get(self, request, storeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             params = request.query_params
#             slug = params.get('slug')
#             if slug:
#                 variant = Variant.objects.filter(slug=slug).select_related('product').first()
#                 if not variant or variant.product.store_id != storeId or variant.product.is_archieved:
#                     return Response({"message": "Product not found"}, status=status.HTTP_404_NOT_FOUND)

#                 product = variant.product
#                 ratings = Review.objects.filter(product=product).aggregate(avg_rating=Avg('rating'), count=Count('id'))
#                 response = {
#                     "variant": VariantSerializer(variant).data,
#                     "product": ProductSerializer(product).data,
#                     "averageRating": ratings['avg_rating'] or 0,
#                     "numberOfRatings": ratings['count'] or 0,
#                 }
#                 return Response(response, status=status.HTTP_200_OK)

#             categoryId = params.get('categoryId')
#             subCategoryId = params.get('subCategoryId')
#             brandId = params.get('brandId')
#             colorId = params.get('colorId')
#             sizeId = params.get('sizeId')
#             type = params.get('type')
#             page = int(params.get('page', 1))
#             limit = int(params.get('limit', 12))
#             price = params.get('price')
#             locationGroupId = params.get('locationGroupId')
#             pincode = params.get('pincode')
#             isFeatured = params.get('isFeatured')
#             variantIds = params.getlist('variantIds')
#             includeRelated = params.get('includeRelated') == 'true'
#             rating = params.get('rating')
#             discount = params.get('discount')

#             resolvedLocationGroupId = locationGroupId
#             if pincode and not locationGroupId:
#                 location = Location.objects.filter(store_id=storeId, pincode=pincode).first()
#                 if not location:
#                     return Response({"message": "Invalid pincode"}, status=status.HTTP_404_NOT_FOUND)
#                 resolvedLocationGroupId = location.location_group_id

#             where = Q(store_id=storeId, is_archieved=False)

#             if categoryId:
#                 where &= Q(category_id=categoryId)

#             if subCategoryId:
#                 where &= Q(sub_category_id=subCategoryId)

#             if brandId:
#                 where &= Q(brand_id=brandId)

#             if colorId or sizeId:
#                 where &= Q(variants__color_id=colorId) if colorId else Q()
#                 where &= Q(variants__size_id=sizeId) if sizeId else Q()

#             if type:
#                 where &= Q(type=type)

#             if isFeatured:
#                 where &= Q(is_featured=isFeatured == 'true')

#             if variantIds:
#                 where &= Q(variants__id__in=variantIds)

#             if price:
#                 min_price, max_price = map(int, price.split('-')) if '-' in price else (int(price), None)
#                 if min_price or max_price:
#                     where &= Q(variants__variant_prices__price__gte=min_price) if min_price else Q()
#                     where &= Q(variants__variant_prices__price__lte=max_price) if max_price else Q()
#                     if resolvedLocationGroupId:
#                         where &= Q(variants__variant_prices__location_group_id=resolvedLocationGroupId)

#             products = Product.objects.filter(where).select_related('brand', 'category', 'sub_category').prefetch_related('variants', 'variants__size', 'variants__color', 'variants__images', 'variants__variant_prices', 'variants__variant_prices__location_group', 'variants__variant_specifications', 'variants__variant_specifications__specification_field', 'variants__variant_specifications__specification_field__group', 'reviews').distinct().order_by('-created_at')[(page-1)*limit:page*limit]

#             total_count = Product.objects.filter(where).count()

#             products_with_ratings = []
#             for product in products:
#                 average_rating = product.reviews.aggregate(avg=Avg('rating'))['avg'] or 0
#                 number_of_ratings = product.reviews.count()
#                 products_with_ratings.append({
#                     'product': ProductSerializer(product).data,
#                     'averageRating': average_rating,
#                     'numberOfRatings': number_of_ratings
#                 })

#             response = {
#                 'products': products_with_ratings,
#                 'totalCount': total_count
#             }

#             return Response(response, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class ProductDetailView(APIView):
#     def get_permissions(self):
#         if self.request.method == 'GET':
#             return [AllowAny()]
#         return [IsAuthenticated(), IsStoreOwner()]

#     def patch(self, request, storeId, productId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
#             if not productId:
#                 return Response({"message": "Product ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             product = Product.objects.filter(id=productId, store_id=storeId).first()
#             if not product:
#                 return Response({"message": "Product not found"}, status=status.HTTP_404_NOT_FOUND)

#             serializer = ProductSerializer(product, data=request.data, partial=True, context={'view': self})
#             if serializer.is_valid():
#                 serializer.save()
#                 return Response(serializer.data, status=status.HTTP_200_OK)
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def delete(self, request, storeId, productId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
#             if not productId:
#                 return Response({"message": "Product ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             product = Product.objects.filter(id=productId, store_id=storeId).first()
#             if not product:
#                 return Response({"message": "Product not found"}, status=status.HTTP_404_NOT_FOUND)

#             product_data = ProductSerializer(product).data
#             product.delete()
#             return Response(product_data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def get(self, request, storeId, productId):
#         try:
#             if not productId:
#                 return Response({"message": "Product ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             product = Product.objects.filter(id=productId, is_archieved=False).select_related('brand', 'category', 'sub_category').prefetch_related('variants', 'variants__size', 'variants__color', 'variants__images', 'variants__variant_prices', 'variants__variant_prices__location_group', 'variants__variant_specifications', 'variants__variant_specifications__specification_field', 'variants__variant_specifications__specification_field__group', 'reviews').first()
#             if not product:
#                 return Response({"message": "Product not found"}, status=status.HTTP_404_NOT_FOUND)

#             include_related = request.query_params.get('includeRelated') == 'true'
#             categoryId = request.query_params.get('categoryId')
#             locationGroupId = request.query_params.get('locationGroupId')
#             pincode = request.query_params.get('pincode')

#             resolved_location_group_id = locationGroupId
#             if pincode and not locationGroupId:
#                 location = Location.objects.filter(store_id=storeId, pincode=pincode).first()
#                 if not location:
#                     return Response({"message": "Invalid pincode"}, status=status.HTTP_404_NOT_FOUND)
#                 resolved_location_group_id = location.location_group_id

#             related_products = []
#             if include_related and product.category:
#                 related_products = Product.objects.filter(category=product.category, id__ne=product.id, is_archieved=False).select_related('brand', 'category', 'sub_category').prefetch_related('variants', 'variants__size', 'variants__color', 'variants__images', 'variants__variant_prices', 'variants__variant_prices__location_group', 'variants__variant_specifications', 'variants__variant_specifications__specification_field', 'variants__specification_field__group', 'reviews').order_by('-created_at')[:4]

#             average_rating = product.reviews.aggregate(avg=Avg('rating'))['avg'] or 0
#             number_of_ratings = product.reviews.count()

#             response = {
#                 'relatedProducts': ProductSerializer(related_products, many=True).data if include_related else None,
#                 'averageRating': average_rating,
#                 'numberOfRatings': number_of_ratings,
#                 'product': ProductSerializer(product).data
#             }

#             return Response(response, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class ReviewListCreateView(APIView):
#     def get_permissions(self):
#         if self.request.method == 'GET':
#             return [AllowAny()]
#         return [IsAuthenticated()]

#     def post(self, request, storeId, productId):
#         try:
#             if not productId:
#                 return Response({"message": "Product ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             product = Product.objects.filter(id=productId).first()
#             if not product:
#                 return Response({"message": "Product not found"}, status=status.HTTP_404_NOT_FOUND)

#             serializer = ReviewSerializer(data=request.data, context={'view': self})
#             if serializer.is_valid():
#                 serializer.save(product=product)
#                 return Response(serializer.data, status=status.HTTP_201_CREATED)
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

#     def get(self, request, storeId, productId):
#         try:
#             if not productId:
#                 return Response({"message": "Product ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             product = Product.objects.filter(id=productId).first()
#             if not product:
#                 return Response({"message": "Product not found"}, status=status.HTTP_404_NOT_FOUND)

#             page = int(request.query_params.get('page', 1))
#             limit = int(request.query_params.get('limit', 10))
#             reviews = Review.objects.filter(product_id=productId).order_by('-rating', '-created_at')[(page-1)*limit:page*limit]
#             return Response(ReviewSerializer(reviews, many=True).data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class ReviewDetailView(APIView):
#     permission_classes = [IsAuthenticated]

#     def delete(self, request, storeId, productId, reviewId):
#         try:
#             if not reviewId:
#                 return Response({"message": "Review ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             review = Review.objects.filter(id=reviewId, product_id=productId).first()
#             if not review:
#                 return Response({"message": "Review not found"}, status=status.HTTP_404_NOT_FOUND)

#             review_data = ReviewSerializer(review).data
#             review.delete()
#             return Response(review_data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class RecentlyViewedView(APIView):
#     permission_classes = [AllowAny]

#     def post(self, request, storeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             data = request.data
#             productIds = data.get('productIds', [])
#             locationGroupId = data.get('locationGroupId')

#             if not productIds or not isinstance(productIds, list):
#                 return Response({"message": "Product IDs are required and must be a non-empty array"}, status=status.HTTP_400_BAD_REQUEST)

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             products = Product.objects.filter(id__in=productIds, store_id=storeId).select_related('brand', 'category', 'sub_category').prefetch_related('variants', 'variants__size', 'variants__color', 'variants__images', 'variants__variant_prices', 'variants__variant_prices__location_group', 'variants__variant_specifications', 'variants__variant_specifications__specification_field', 'variants__variant_specifications__specification_field__group', 'reviews')

#             products_with_ratings = []
#             for product in products:
#                 average_rating = product.reviews.aggregate(avg=Avg('rating'))['avg'] or 0
#                 number_of_ratings = product.reviews.count()
#                 products_with_ratings.append({
#                     'product': ProductSerializer(product).data,
#                     'averageRating': average_rating,
#                     'numberOfRatings': number_of_ratings
#                 })

#             return Response(products_with_ratings, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class HotDealsView(APIView):
#     permission_classes = [AllowAny]

#     def get(self, request, storeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             params = request.query_params
#             categoryId = params.get('categoryId')
#             page = int(params.get('page', 1))
#             limit = int(params.get('limit', 12))
#             timeFrame = params.get('timeFrame', '30 days')
#             pincode = params.get('pincode')

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             start_date = None
#             if timeFrame != 'all time':
#                 days = {
#                     '7 days': 7,
#                     '30 days': 30,
#                     '90 days': 90
#                 }.get(timeFrame, 30)
#                 start_date = timezone.now() - timedelta(days=days)

#             location_group_id = None
#             if pincode:
#                 location = Location.objects.filter(store_id=storeId, pincode=pincode).first()
#                 if not location:
#                     return Response({"message": "Invalid pincode"}, status=status.HTTP_404_NOT_FOUND)
#                 location_group_id = location.location_group_id

#             where = Q(store_id=storeId, is_paid=True)
#             if start_date:
#                 where &= Q(created_at__gte=start_date)

#             orders = Order.objects.filter(where).values_list('id', flat=True)
#             if not orders:
#                 return Response([], status=status.HTTP_200_OK)

#             order_items = OrderItem.objects.filter(order_id__in=orders).annotate(total_quantity=Sum('quantity')).values('variant__product_id').annotate(total_sold=Coalesce(Sum('quantity'), 0)).order_by('-total_sold')

#             product_ids = [item['variant__product_id'] for item in order_items]

#             products = Product.objects.filter(id__in=product_ids, store_id=storeId, is_archieved=False).select_related('brand', 'category', 'sub_category').prefetch_related('variants', 'variants__size', 'variants__color', 'variants__images', 'variants__variant_prices', 'variants__variant_prices__location_group', 'variants__variant_specifications', 'variants__variant_specifications__specification_field', 'variants__variant_specifications__specification_field__group', 'reviews')

#             results = []
#             for product in products:
#                 average_rating = product.reviews.aggregate(avg=Avg('rating'))['avg'] or 0
#                 number_of_ratings = product.reviews.count()
#                 results.append({
#                     'product': ProductSerializer(product).data,
#                     'averageRating': average_rating,
#                     'numberOfRatings': number_of_ratings
#                 })

#             return Response(results, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# class SearchItemView(APIView):
#     permission_classes = [AllowAny]

#     def get(self, request, storeId):
#         try:
#             if not storeId:
#                 return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

#             params = request.query_params
#             query = params.get('query', '').strip()
#             brandName = params.get('brandName')
#             page = int(params.get('page', 1))
#             limit = int(params.get('limit', 12))

#             store = Store.objects.filter(id=storeId).first()
#             if not store:
#                 return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

#             if not query:
#                 brands = Brand.objects.filter(store_id=storeId).order_by('-created_at')[:limit//4]
#                 categories = Category.objects.filter(store_id=storeId).order_by('-created_at')[:limit//4]
#                 subcategories = SubCategory.objects.filter(store_id=storeId).order_by('-created_at')[:limit//4]
#                 products = Product.objects.filter(store_id=storeId).select_related('brand', 'category', 'sub_category').prefetch_related('variants', 'reviews').order_by('-created_at')[(page-1)*limit:page*limit]

#                 is_suggested = True
#             else:
#                 brands = Brand.objects.filter(store_id=storeId, name__icontains=query)[:limit//4]
#                 categories = Category.objects.filter(store_id=storeId, name__icontains=query)[:limit//4]
#                 subcategories = SubCategory.objects.filter(store_id=storeId, name__icontains=query)[:limit//4]

#                 variants = Variant.objects.filter(product__store_id=storeId, Q(name__icontains=query) | Q(description__icontains=query) | Q(about__icontains=query)).select_related('product', 'product__brand', 'product__category', 'product__sub_category').prefetch_related('product__variants', 'product__reviews')
#                 products = [variant.product for variant in variants]

#                 if brandName:
#                     brand = Brand.objects.filter(store_id=storeId, name=brandName).first()
#                     if not brand:
#                         return Response({"message": "Brand not found"}, status=status.HTTP_404_NOT_FOUND)
#                     variants = variants.filter(product__brand=brand)

#                 is_suggested = False

#             products_with_ratings = []
#             for product in products:
#                 average_rating = product.reviews.aggregate(avg=Avg('rating'))['avg'] or 0
#                 number_of_ratings = product.reviews.count()
#                 products_with_ratings.append({
#                     'product': ProductSerializer(product).data,
#                     'averageRating': average_rating,
#                     'numberOfRatings': number_of_ratings
#                 })

#             response = {
#                 'brands': BrandSerializer(brands, many=True).data,
#                 'categories': CategorySerializer(categories, many=True).data,
#                 'subCategories': SubCategorySerializer(subcategories, many=True).data,
#                 'products': products_with_ratings,
#                 'pagination': {
#                     'page': page,
#                     'limit': limit,
#                     'totalBrands': brands.count(),
#                     'totalCategories': categories.count(),
#                     'totalSubCategories': subcategories.count(),
#                     'totalProducts': len(products)
#                 },
#                 'isSuggested': is_suggested
#             }

#             return Response(response, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"message": "Internal server error", "error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )