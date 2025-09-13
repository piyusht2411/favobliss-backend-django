from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status
from ..serializers import ProductSerializer, BrandSerializer, CategorySerializer, SubCategorySerializer
from ..models import Store, Product, Variant, Location, Review, Order, OrderItem, Brand, Category, SubCategory
from django.db.models import Q, Avg, Count, Sum
from django.utils import timezone
from datetime import timedelta
from django.db.models.functions import Coalesce

class RecentlyViewedView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, storeId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            data = request.data
            productIds = data.get('productIds', [])
            locationGroupId = data.get('locationGroupId')

            if not productIds or not isinstance(productIds, list):
                return Response({"message": "Product IDs are required and must be a non-empty array"}, status=status.HTTP_400_BAD_REQUEST)

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            products = Product.objects.filter(id__in=productIds, store_id=storeId).select_related('brand', 'category', 'sub_category').prefetch_related('variants', 'variants__size', 'variants__color', 'variants__images', 'variants__variant_prices', 'variants__variant_prices__location_group', 'variants__variant_specifications', 'variants__variant_specifications__specification_field', 'variants__variant_specifications__specification_field__group', 'reviews')

            products_with_ratings = []
            for product in products:
                average_rating = product.reviews.aggregate(avg=Avg('rating'))['avg'] or 0
                number_of_ratings = product.reviews.count()
                products_with_ratings.append({
                    'product': ProductSerializer(product).data,
                    'averageRating': average_rating,
                    'numberOfRatings': number_of_ratings
                })

            return Response(products_with_ratings, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class HotDealsView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, storeId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            params = request.query_params
            categoryId = params.get('categoryId')
            page = int(params.get('page', 1))
            limit = int(params.get('limit', 12))
            timeFrame = params.get('timeFrame', '30 days')
            pincode = params.get('pincode')

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            start_date = None
            if timeFrame != 'all time':
                days = {
                    '7 days': 7,
                    '30 days': 30,
                    '90 days': 90
                }.get(timeFrame, 30)
                start_date = timezone.now() - timedelta(days=days)

            location_group_id = None
            if pincode:
                location = Location.objects.filter(store_id=storeId, pincode=pincode).first()
                if not location:
                    return Response({"message": "Invalid pincode"}, status=status.HTTP_404_NOT_FOUND)
                location_group_id = location.location_group_id

            where = Q(store_id=storeId, is_paid=True)
            if start_date:
                where &= Q(created_at__gte=start_date)

            orders = Order.objects.filter(where).values_list('id', flat=True)
            if not orders:
                return Response([], status=status.HTTP_200_OK)

            order_items = OrderItem.objects.filter(order_id__in=orders).annotate(total_quantity=Sum('quantity')).values('variant__product_id').annotate(total_sold=Coalesce(Sum('quantity'), 0)).order_by('-total_sold')

            product_ids = [item['variant__product_id'] for item in order_items]

            products = Product.objects.filter(id__in=product_ids, store_id=storeId, is_archieved=False).select_related('brand', 'category', 'sub_category').prefetch_related('variants', 'variants__size', 'variants__color', 'variants__images', 'variants__variant_prices', 'variants__variant_prices__location_group', 'variants__variant_specifications', 'variants__variant_specifications__specification_field', 'variants__variant_specifications__specification_field__group', 'reviews')

            results = []
            for product in products:
                average_rating = product.reviews.aggregate(avg=Avg('rating'))['avg'] or 0
                number_of_ratings = product.reviews.count()
                results.append({
                    'product': ProductSerializer(product).data,
                    'averageRating': average_rating,
                    'numberOfRatings': number_of_ratings
                })

            return Response(results, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class SearchItemView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, storeId):
        try:
            if not storeId:
                return Response({"message": "Store ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            params = request.query_params
            query = params.get('query', '').strip()
            brandName = params.get('brandName')
            page = int(params.get('page', 1))
            limit = int(params.get('limit', 12))

            store = Store.objects.filter(id=storeId).first()
            if not store:
                return Response({"message": "Store does not exist"}, status=status.HTTP_404_NOT_FOUND)

            start = (page - 1) * limit
            end = page * limit

            if not query:
                brands = Brand.objects.filter(store_id=storeId).order_by('-created_at')[start:end//4]
                categories = Category.objects.filter(store_id=storeId).order_by('-created_at')[start:end//4]
                subcategories = SubCategory.objects.filter(store_id=storeId).order_by('-created_at')[start:end//4]
                products = Product.objects.filter(store_id=storeId, is_archieved=False).select_related('brand', 'category', 'sub_category').prefetch_related('variants', 'reviews').order_by('-created_at')[start:end]
                is_suggested = True
            else:
                # Combine search conditions using Q objects
                search_query = Q(name__icontains=query) | Q(description__icontains=query) | Q(about__icontains=query)
                brands = Brand.objects.filter(store_id=storeId, name__icontains=query)[start:end//4]
                categories = Category.objects.filter(store_id=storeId, name__icontains=query)[start:end//4]
                subcategories = SubCategory.objects.filter(store_id=storeId, name__icontains=query)[start:end//4]

                variants = Variant.objects.filter(
                    Q(product__store_id=storeId) & search_query
                ).select_related('product', 'product__brand', 'product__category', 'product__sub_category').prefetch_related('product__variants', 'product__reviews')

                if brandName:
                    brand = Brand.objects.filter(store_id=storeId, name=brandName).first()
                    if not brand:
                        return Response({"message": "Brand not found"}, status=status.HTTP_404_NOT_FOUND)
                    variants = variants.filter(product__brand=brand)

                # Get unique products from variants
                products = Product.objects.filter(
                    id__in=variants.values_list('product_id', flat=True),
                    is_archieved=False
                ).select_related('brand', 'category', 'sub_category').prefetch_related('variants', 'reviews').distinct()[start:end]
                is_suggested = False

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
                'brands': BrandSerializer(brands, many=True).data,
                'categories': CategorySerializer(categories, many=True).data,
                'subCategories': SubCategorySerializer(subcategories, many=True).data,
                'products': products_with_ratings,
                'pagination': {
                    'page': page,
                    'limit': limit,
                    'totalBrands': Brand.objects.filter(store_id=storeId, name__icontains=query).count() if query else Brand.objects.filter(store_id=storeId).count(),
                    'totalCategories': Category.objects.filter(store_id=storeId, name__icontains=query).count() if query else Category.objects.filter(store_id=storeId).count(),
                    'totalSubCategories': SubCategory.objects.filter(store_id=storeId, name__icontains=query).count() if query else SubCategory.objects.filter(store_id=storeId).count(),
                    'totalProducts': len(products)
                },
                'isSuggested': is_suggested
            }

            return Response(response, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )