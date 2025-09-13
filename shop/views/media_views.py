from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
import cloudinary.uploader
import time

class ImageUploadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        try:
            file = request.FILES.get('image')
            if not file:
                return Response({"message": "No file uploaded"}, status=status.HTTP_400_BAD_REQUEST)

            allowed_types = ["image/jpeg", "image/png", "image/gif", "image/webp"]
            if file.content_type not in allowed_types:
                return Response(
                    {"message": "Invalid file type. Only JPEG, PNG, GIF, and WebP are allowed."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            max_size = 5 * 1024 * 1024  # 5MB
            if file.size > max_size:
                return Response(
                    {"message": "File size exceeds 5MB limit."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            public_id = f"{int(time.time())}-{file.name}"
            result = cloudinary.uploader.upload(
                file,
                folder="product-images",
                public_id=public_id,
                resource_type="image"
            )

            return Response({"url": result['secure_url']}, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class VideoUploadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        try:
            file = request.FILES.get('video')
            if not file:
                return Response({"message": "No video file provided"}, status=status.HTTP_400_BAD_REQUEST)

            result = cloudinary.uploader.upload(
                file,
                resource_type="video",
                folder="product_videos",
                chunk_size=6000000,
                eager=[{"quality": "auto", "fetch_format": "auto"}],
                eager_async=True
            )

            return Response({"url": result['secure_url']}, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"message": "Internal server error", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )