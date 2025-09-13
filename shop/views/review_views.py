from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework import status
from ..serializers import ReviewSerializer
from ..models import Product, Review

class ReviewListCreateView(APIView):
    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAuthenticated()]

    def post(self, request, storeId, productId):
        try:
            if not productId:
                return Response({"message": "Product ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            product = Product.objects.filter(id=productId).first()
            if not product:
                return Response({"message": "Product not found"}, status=status.HTTP_404_NOT_FOUND)

            serializer = ReviewSerializer(data=request.data, context={'view': self})
            if serializer.is_valid():
                serializer.save(product=product)
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def get(self, request, storeId, productId):
        try:
            if not productId:
                return Response({"message": "Product ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            product = Product.objects.filter(id=productId).first()
            if not product:
                return Response({"message": "Product not found"}, status=status.HTTP_404_NOT_FOUND)

            page = int(request.query_params.get('page', 1))
            limit = int(request.query_params.get('limit', 10))
            reviews = Review.objects.filter(product_id=productId).order_by('-rating', '-created_at')[(page-1)*limit:page*limit]
            return Response(ReviewSerializer(reviews, many=True).data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class ReviewDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, storeId, productId, reviewId):
        try:
            if not reviewId:
                return Response({"message": "Review ID is required"}, status=status.HTTP_400_BAD_REQUEST)

            review = Review.objects.filter(id=reviewId, product_id=productId).first()
            if not review:
                return Response({"message": "Review not found"}, status=status.HTTP_404_NOT_FOUND)

            review_data = ReviewSerializer(review).data
            review.delete()
            return Response(review_data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )