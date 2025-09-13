from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework import status
from ..serializers import ProductSerializer, VariantSerializer
from ..permissions import IsStoreOwner
from ..models import Store, Product, Variant, Location, Review
from django.db.models import Q, Avg, Count

class ProductListCreateView(APIView):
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

            serializer = ProductSerializer(data=request.data, context={'view': self})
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

            params = request.query_params
            slug = params.get('slug')
            if slug:
                variant = Variant.objects.filter(slug=slug).select_related('product').first()
                if not variant or variant.product.store_id != storeId or variant.product.is_archieved:
                    return Response({"message": "Product not found"}, status=status.HTTP_404_NOT_FOUND)

                product = variant.product
                ratings = Review.objects.filter(product=product).aggregate(avg_rating=Avg('rating'), count=Count('id'))
                response = {
                    "variant": VariantSerializer(variant).data,
                    "product": ProductSerializer(product).data,
                    "averageRating": ratings['avg_rating'] or 0,
                    "numberOfRatings": ratings['count'] or 0,
                }
                return Response(response, status=status.HTTP_200_OK)

            categoryId = params.get('categoryId')
            subCategoryId = params.get('subCategoryId')
            brandId = params.get('brandId')
            colorId = params.get('colorId')
            sizeId = params.get('sizeId')
            type = params.get('type')
            page = int(params.get('page', 1))
            limit = int(params.get('limit', 12))
            price = params.get('price')
            locationGroupId = params.get('locationGroupId')
            pincode = params.get('pincode')
            isFeatured = params.get('isFeatured')
            variantIds = params.getlist('variantIds')
            includeRelated = params.get('includeRelated') == 'true'
            rating = params.get('rating')
            discount = params.get('discount')

            resolvedLocationGroupId = locationGroupId
            if pincode and not locationGroupId:
                location = Location.objects.filter(store_id=storeId, pincode=pincode).first()
                if not location:
                    return Response({"message": "Invalid pincode"}, status=status.HTTP_404_NOT_FOUND)
                resolvedLocationGroupId = location.location_group_id

            where = Q(store_id=storeId, is_archieved=False)

            if categoryId:
                where &= Q(category_id=categoryId)

            if subCategoryId:
                where &= Q(sub_category_id=subCategoryId)

            if brandId:
                where &= Q(brand_id=brandId)

            if colorId or sizeId:
                where &= Q(variants__color_id=colorId) if colorId else Q()
                where &= Q(variants__size_id=sizeId) if sizeId else Q()

            if type:
                where &= Q(type=type)

            if isFeatured:
                where &= Q(is_featured=isFeatured == 'true')

            if variantIds:
                where &= Q(variants__id__in=variantIds)

            if price:
                min_price, max_price = map(int, price.split('-')) if '-' in price else (int(price), None)
                if min_price or max_price:
                    where &= Q(variants__variant_prices__price__gte=min_price) if min_price else Q()
                    where &= Q(variants__variant_prices__price__lte=max_price) if max_price else Q()
                    if resolvedLocationGroupId:
                        where &= Q(variants__variant_prices__location_group_id=resolvedLocationGroupId)

            products = Product.objects.filter(where).select_related('brand', 'category', 'sub_category').prefetch_related('variants', 'variants__size', 'variants__color', 'variants__images', 'variants__variant_prices', 'variants__variant_prices__location_group', 'variants__variant_specifications', 'variants__variant_specifications__specification_field', 'variants__variant_specifications__specification_field__group', 'reviews').distinct().order_by('-created_at')[(page-1)*limit:page*limit]

            total_count = Product.objects.filter(where).count()

            products_with_ratings = []
            for product in products:
                average_rating = product.reviews.aggregate(avg=Avg('rating'))['avg'] or 0
                number_of_ratings = product.reviews.count()
                products_with_ratings.append({
                    'product': ProductSerializer(product).data,
                    'averageRating': average_rating,
                    'numberOfRatings': number_of_ratings
                })

            response = {
                'products': products_with_ratings,
                'totalCount': total_count
            }

            return Response(response, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class ProductDetailView(APIView):
    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAuthenticated(), IsStoreOwner()]

    def patch(self, request, storeId, productId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
            if not productId:
                return Response({"message": "Product ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            product = Product.objects.filter(id=productId, store_id=storeId).first()
            if not product:
                return Response({"message": "Product not found"}, status=status.HTTP_404_NOT_FOUND)

            serializer = ProductSerializer(product, data=request.data, partial=True, context={'view': self})
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def delete(self, request, storeId, productId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)
            if not productId:
                return Response({"message": "Product ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            product = Product.objects.filter(id=productId, store_id=storeId).first()
            if not product:
                return Response({"message": "Product not found"}, status=status.HTTP_404_NOT_FOUND)

            product_data = ProductSerializer(product).data
            product.delete()
            return Response(product_data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def get(self, request, storeId, productId):
        try:
            if not productId:
                return Response({"message": "Product ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            product = Product.objects.filter(id=productId, is_archieved=False).select_related('brand', 'category', 'sub_category').prefetch_related('variants', 'variants__size', 'variants__color', 'variants__images', 'variants__variant_prices', 'variants__variant_prices__location_group', 'variants__variant_specifications', 'variants__variant_specifications__specification_field', 'variants__variant_specifications__specification_field__group', 'reviews').first()
            if not product:
                return Response({"message": "Product not found"}, status=status.HTTP_404_NOT_FOUND)

            include_related = request.query_params.get('includeRelated') == 'true'
            categoryId = request.query_params.get('categoryId')
            locationGroupId = request.query_params.get('locationGroupId')
            pincode = request.query_params.get('pincode')

            resolved_location_group_id = locationGroupId
            if pincode and not locationGroupId:
                location = Location.objects.filter(store_id=storeId, pincode=pincode).first()
                if not location:
                    return Response({"message": "Invalid pincode"}, status=status.HTTP_404_NOT_FOUND)
                resolved_location_group_id = location.location_group_id

            related_products = []
            if include_related and product.category:
                related_products = Product.objects.filter(category=product.category, id__ne=product.id, is_archieved=False).select_related('brand', 'category', 'sub_category').prefetch_related('variants', 'variants__size', 'variants__color', 'variants__images', 'variants__variant_prices', 'variants__variant_prices__location_group', 'variants__variant_specifications', 'variants__variant_specifications__specification_field', 'variants__specification_field__group', 'reviews').order_by('-created_at')[:4]

            average_rating = product.reviews.aggregate(avg=Avg('rating'))['avg'] or 0
            number_of_ratings = product.reviews.count()

            response = {
                'relatedProducts': ProductSerializer(related_products, many=True).data if include_related else None,
                'averageRating': average_rating,
                'numberOfRatings': number_of_ratings,
                'product': ProductSerializer(product).data
            }

            return Response(response, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )