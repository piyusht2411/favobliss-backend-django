from rest_framework import serializers
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import Store, Brand, Category, SubCategory, Color, Coupon, CouponProduct, Size, Product, Location, LocationGroup, SpecificationGroup, SpecificationField, Variant, VariantImage, VariantPrice, VariantSpecification, Review, ReviewCategoryRating, ReviewImage, ReviewVideo, Order, OrderItem
from django.core.validators import RegexValidator

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'name', 'image', 'email_verified']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            name=validated_data.get('name', ''),
            image=validated_data.get('image', '')
        )
        return user

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['user_id'] = str(user.id)
        return token

class StoreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Store
        fields = ['id', 'name', 'user']
        read_only_fields = ['user']

class LocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = ['id', 'pincode', 'city', 'state', 'country', 'store', 'created_at', 'updated_at']
        read_only_fields = ['store', 'created_at', 'updated_at']

    def validate(self, data):
        if not data.get('pincode'):
            raise serializers.ValidationError({"pincode": "Pincode is required."})
        if not data.get('city'):
            raise serializers.ValidationError({"city": "City is required."})
        if not data.get('state'):
            raise serializers.ValidationError({"state": "State is required."})
        if not data.get('country'):
            raise serializers.ValidationError({"country": "Country is required."})
        return data

class LocationGroupSerializer(serializers.ModelSerializer):
    locations = LocationSerializer(many=True, required=False)

    class Meta:
        model = LocationGroup
        fields = ['id', 'name', 'is_cod_available', 'delivery_days', 'is_express_delivery', 'express_delivery_text', 'store', 'locations', 'created_at', 'updated_at']
        read_only_fields = ['store', 'created_at', 'updated_at']

    def validate(self, data):
        if not data.get('name'):
            raise serializers.ValidationError({"name": "Name is required."})
        if data.get('is_cod_available') is None:
            raise serializers.ValidationError({"is_cod_available": "Cash on Delivery availability is required."})
        if not data.get('delivery_days'):
            raise serializers.ValidationError({"delivery_days": "Delivery days are required."})
        return data

    def create(self, validated_data):
        location_data = validated_data.pop('locations', [])
        store_id = self.context['view'].kwargs.get('storeId')
        location_group = LocationGroup.objects.create(store_id=store_id, **validated_data)
        for location in location_data:
            location_obj = Location.objects.get(id=location['id'])
            location_group.locations.add(location_obj)
        return location_group

    def update(self, instance, validated_data):
        location_data = validated_data.pop('locations', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if location_data is not None:
            instance.locations.clear()
            for location in location_data:
                location_obj = Location.objects.get(id=location['id'])
                instance.locations.add(location_obj)
        return instance

class SpecificationGroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = SpecificationGroup
        fields = ['id', 'name', 'store', 'created_at', 'updated_at']
        read_only_fields = ['store', 'created_at', 'updated_at']

    def validate(self, data):
        if not data.get('name'):
            raise serializers.ValidationError({"name": "Name is required."})
        return data

class SpecificationFieldSerializer(serializers.ModelSerializer):
    group = SpecificationGroupSerializer(read_only=True)

    class Meta:
        model = SpecificationField
        fields = ['id', 'name', 'group', 'store', 'created_at', 'updated_at']
        read_only_fields = ['store', 'created_at', 'updated_at']

    def validate(self, data):
        store_id = self.context['view'].kwargs.get('storeId')
        group_id = data.get('group').id if data.get('group') else self.context['request'].data.get('groupId')
        if not group_id:
            raise serializers.ValidationError({"groupId": "Group ID is required."})
        if not data.get('name'):
            raise serializers.ValidationError({"name": "Name is required."})
        group = SpecificationGroup.objects.filter(id=group_id, store_id=store_id).first()
        if not group:
            raise serializers.ValidationError({"groupId": "Invalid group."})
        return data

    def create(self, validated_data):
        store_id = self.context['view'].kwargs.get('storeId')
        group_id = self.context['request'].data.get('groupId')
        return SpecificationField.objects.create(
            store_id=store_id,
            group_id=group_id,
            **validated_data
        )

    def update(self, instance, validated_data):
        group_id = self.context['request'].data.get('groupId')
        if group_id:
            instance.group_id = group_id
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance

class SubCategorySerializer(serializers.ModelSerializer):
    child_sub_categories = serializers.SerializerMethodField()
    category = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all())
    parent = serializers.PrimaryKeyRelatedField(queryset=SubCategory.objects.all(), allow_null=True)

    class Meta:
        model = SubCategory
        fields = ['id', 'name', 'slug', 'banner_image', 'description', 'review_categories', 'icon', 'category', 'parent', 'store', 'child_sub_categories', 'created_at', 'updated_at']
        read_only_fields = ['store', 'created_at', 'updated_at']

    def get_child_sub_categories(self, obj):
        children = SubCategory.objects.filter(parent=obj).prefetch_related('child_sub_categories')
        return SubCategorySerializer(children, many=True, context=self.context).data

    def validate(self, data):
        store_id = self.context['view'].kwargs.get('storeId')
        if not store_id:
            raise serializers.ValidationError({"store": "Store ID is required."})

        parent = data.get('parent')
        category = data.get('category')
        sub_category_id = self.instance.id if self.instance else None

        if parent:
            parent_subcategory = SubCategory.objects.filter(id=parent.id).first()
            if not parent_subcategory:
                raise serializers.ValidationError({"parent": "Invalid parent subcategory."})
            if parent_subcategory.category != category:
                raise serializers.ValidationError({"parent": "Parent subcategory must belong to the selected category."})
            if parent.id == sub_category_id:
                raise serializers.ValidationError({"parent": "A subcategory cannot be its own parent."})

            # Check for cycles
            current_id = parent.id
            seen_ids = set()
            while current_id:
                if current_id in seen_ids:
                    raise serializers.ValidationError({"parent": "Invalid parent subcategory: creates a cycle."})
                seen_ids.add(current_id)
                parent_obj = SubCategory.objects.filter(id=current_id).first()
                current_id = parent_obj.parent_id if parent_obj and parent_obj.parent_id else None

        if 'slug' in data:
            if self.instance:
                if SubCategory.objects.filter(store_id=store_id, slug=data['slug']).exclude(id=self.instance.id).exists():
                    raise serializers.ValidationError({"slug": "Slug already exists for this store."})
            else:
                if SubCategory.objects.filter(store_id=store_id, slug=data['slug']).exists():
                    raise serializers.ValidationError({"slug": "Slug already exists for this store."})

        return data

class CategorySerializer(serializers.ModelSerializer):
    sub_categories = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'banner_image', 'landing_page_banner', 'description', 'store', 'sub_categories', 'created_at', 'updated_at']
        read_only_fields = ['store', 'created_at', 'updated_at']

    def get_sub_categories(self, obj):
        subcategories = SubCategory.objects.filter(category=obj, parent__isnull=True).prefetch_related('child_sub_categories')
        return SubCategorySerializer(subcategories, many=True, context=self.context).data

    def validate_slug(self, value):
        store_id = self.context['view'].kwargs.get('storeId')
        if not store_id:
            raise serializers.ValidationError("Store ID is required.")
        if self.instance:
            if Category.objects.filter(store_id=store_id, slug=value).exclude(id=self.instance.id).exists():
                raise serializers.ValidationError("Slug already exists for this store.")
        else:
            if Category.objects.filter(store_id=store_id, slug=value).exists():
                raise serializers.ValidationError("Slug already exists for this store.")
        return value

class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = ['id', 'name', 'slug', 'banner_image', 'description', 'card_image', 'store', 'created_at', 'updated_at']
        read_only_fields = ['store', 'created_at', 'updated_at']

    def validate_slug(self, value):
        store_id = self.context['view'].kwargs.get('storeId')
        if not store_id:
            raise serializers.ValidationError("Store ID is required.")
        if self.instance:
            if Brand.objects.filter(store_id=store_id, slug=value).exclude(id=self.instance.id).exists():
                raise serializers.ValidationError("Slug already exists for this store.")
        else:
            if Brand.objects.filter(store_id=store_id, slug=value).exists():
                raise serializers.ValidationError("Slug already exists for this store.")
        return value

class ColorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Color
        fields = ['id', 'name', 'value', 'store', 'created_at', 'updated_at']
        read_only_fields = ['store', 'created_at', 'updated_at']

    def validate(self, data):
        if not data.get('name'):
            raise serializers.ValidationError({"name": "Name is required."})
        if not data.get('value'):
            raise serializers.ValidationError({"value": "Value is required."})
        return data

class CouponProductSerializer(serializers.ModelSerializer):
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all())

    class Meta:
        model = CouponProduct
        fields = ['id', 'product', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']

class CouponSerializer(serializers.ModelSerializer):
    products = CouponProductSerializer(many=True, required=False)

    class Meta:
        model = Coupon
        fields = ['id', 'code', 'value', 'is_active', 'start_date', 'expiry_date', 'usage_per_user', 'used_count', 'description', 'store', 'products', 'created_at', 'updated_at']
        read_only_fields = ['store', 'created_at', 'updated_at']

    def validate(self, data):
        if not data.get('code'):
            raise serializers.ValidationError({"code": "Coupon code is required."})
        if data.get('value') is None or data.get('value') < 0:
            raise serializers.ValidationError({"value": "Valid coupon value is required."})
        if not data.get('start_date'):
            raise serializers.ValidationError({"start_date": "Start date is required."})
        if not data.get('expiry_date'):
            raise serializers.ValidationError({"expiry_date": "Expiry date is required."})
        return data

    def create(self, validated_data):
        product_data = validated_data.pop('products', [])
        store_id = self.context['view'].kwargs.get('storeId')
        coupon = Coupon.objects.create(store_id=store_id, **validated_data)
        for product in product_data:
            CouponProduct.objects.create(coupon=coupon, product=product['product'])
        return coupon

    def update(self, instance, validated_data):
        product_data = validated_data.pop('products', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if product_data is not None:
            instance.products.all().delete()
            for product in product_data:
                CouponProduct.objects.create(coupon=instance, product=product['product'])
        return instance

class SizeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Size
        fields = ['id', 'name', 'value', 'store', 'created_at', 'updated_at']
        read_only_fields = ['store', 'created_at', 'updated_at']

    def validate(self, data):
        if not data.get('name'):
            raise serializers.ValidationError({"name": "Name is required."})
        if not data.get('value'):
            raise serializers.ValidationError({"value": "Value is required."})
        return data

class VariantSpecificationSerializer(serializers.ModelSerializer):
    specification_field = serializers.PrimaryKeyRelatedField(queryset=SpecificationField.objects.all())

    class Meta:
        model = VariantSpecification
        fields = ['id', 'specification_field', 'value', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']

class VariantImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = VariantImage
        fields = ['id', 'url', 'media_type', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']

class VariantPriceSerializer(serializers.ModelSerializer):
    location_group = serializers.PrimaryKeyRelatedField(queryset=LocationGroup.objects.all())

    class Meta:
        model = VariantPrice
        fields = ['id', 'location_group', 'price', 'mrp', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']

class VariantSerializer(serializers.ModelSerializer):
    variant_specifications = VariantSpecificationSerializer(many=True, required=False)
    images = VariantImageSerializer(many=True, required=False)
    variant_prices = VariantPriceSerializer(many=True, required=False)
    size = serializers.PrimaryKeyRelatedField(queryset=Size.objects.all(), allow_null=True)
    color = serializers.PrimaryKeyRelatedField(queryset=Color.objects.all(), allow_null=True)

    class Meta:
        model = Variant
        fields = ['id', 'name', 'slug', 'about', 'description', 'meta_title', 'meta_description', 'meta_keywords', 'open_graph_image', 'stock', 'sku', 'hsn', 'tax', 'gst_in', 'size', 'color', 'variant_specifications', 'images', 'variant_prices', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']

class ProductSerializer(serializers.ModelSerializer):
    variants = VariantSerializer(many=True, required=False)
    category = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all())
    sub_category = serializers.PrimaryKeyRelatedField(queryset=SubCategory.objects.all(), allow_null=True)
    brand = serializers.PrimaryKeyRelatedField(queryset=Brand.objects.all(), allow_null=True)

    class Meta:
        model = Product
        fields = ['id', 'category', 'sub_category', 'brand', 'size_and_fit', 'material_and_care', 'enabled_features', 'express_delivery', 'warranty', 'is_featured', 'is_archieved', 'is_new_arrival', 'variants', 'store', 'created_at', 'updated_at']
        read_only_fields = ['store', 'created_at', 'updated_at']

    def validate(self, data):
        if not data.get('category'):
            raise serializers.ValidationError({"category": "Category is required."})
        return data

    def create(self, validated_data):
        variants_data = validated_data.pop('variants', [])
        store_id = self.context['view'].kwargs.get('storeId')
        product = Product.objects.create(store_id=store_id, **validated_data)
        for variant_data in variants_data:
            variant_specifications_data = variant_data.pop('variant_specifications', [])
            images_data = variant_data.pop('images', [])
            variant_prices_data = variant_data.pop('variant_prices', [])
            variant = Variant.objects.create(product=product, **variant_data)
            for spec_data in variant_specifications_data:
                VariantSpecification.objects.create(variant=variant, **spec_data)
            for image_data in images_data:
                VariantImage.objects.create(variant=variant, **image_data)
            for price_data in variant_prices_data:
                VariantPrice.objects.create(variant=variant, **price_data)
        return product

    def update(self, instance, validated_data):
        variants_data = validated_data.pop('variants', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if variants_data is not None:
            instance.variants.all().delete()
            for variant_data in variants_data:
                variant_specifications_data = variant_data.pop('variant_specifications', [])
                images_data = variant_data.pop('images', [])
                variant_prices_data = variant_data.pop('variant_prices', [])
                variant = Variant.objects.create(product=instance, **variant_data)
                for spec_data in variant_specifications_data:
                    VariantSpecification.objects.create(variant=variant, **spec_data)
                for image_data in images_data:
                    VariantImage.objects.create(variant=variant, **image_data)
                for price_data in variant_prices_data:
                    VariantPrice.objects.create(variant=variant, **price_data)
        return instance

class ReviewCategoryRatingSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReviewCategoryRating
        fields = ['id', 'category_name', 'rating', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']

class ReviewImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReviewImage
        fields = ['id', 'url', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']

class ReviewVideoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReviewVideo
        fields = ['id', 'url', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']

class ReviewSerializer(serializers.ModelSerializer):
    category_ratings = ReviewCategoryRatingSerializer(many=True, required=False)
    images = ReviewImageSerializer(many=True, required=False)
    videos = ReviewVideoSerializer(many=True, required=False)

    class Meta:
        model = Review
        fields = ['id', 'user_name', 'user_id', 'rating', 'text', 'category_ratings', 'images', 'videos', 'product', 'created_at', 'updated_at']
        read_only_fields = ['product', 'created_at', 'updated_at']

    def validate(self, data):
        product_id = self.context['view'].kwargs.get('productId')
        product = Product.objects.filter(id=product_id).first()
        if not product:
            raise serializers.ValidationError({"product": "Product does not exist."})
        return data

    def create(self, validated_data):
        category_ratings_data = validated_data.pop('category_ratings', [])
        images_data = validated_data.pop('images', [])
        videos_data = validated_data.pop('videos', [])
        product_id = self.context['view'].kwargs.get('productId')
        review = Review.objects.create(product_id=product_id, **validated_data)
        for cr_data in category_ratings_data:
            ReviewCategoryRating.objects.create(review=review, **cr_data)
        for image_data in images_data:
            ReviewImage.objects.create(review=review, **image_data)
        for video_data in videos_data:
            ReviewVideo.objects.create(review=review, **video_data)
        return review

class OrderItemSerializer(serializers.ModelSerializer):
    variant = VariantSerializer(read_only=True)
    variant_id = serializers.PrimaryKeyRelatedField(queryset=Variant.objects.all(), source='variant')

    class Meta:
        model = OrderItem
        fields = ['id', 'variant', 'variant_id', 'quantity', 'price', 'mrp', 'name', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']

class OrderSerializer(serializers.ModelSerializer):
    order_items = OrderItemSerializer(many=True, source='order_items', required=True)
    store_id = serializers.PrimaryKeyRelatedField(queryset=Store.objects.all(), write_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'store_id', 'phone', 'address', 'is_paid', 'is_completed', 'gst_number',
            'discount', 'order_number', 'invoice_number', 'status', 'estimated_delivery_days',
            'customer_id', 'customer_name', 'customer_email', 'zip_code', 'order_items',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['order_number', 'invoice_number', 'status', 'estimated_delivery_days', 'created_at', 'updated_at']

    def validate(self, data):
        if not data.get('order_items') or len(data['order_items']) == 0:
            raise serializers.ValidationError({"orderItems": "Order items are required."})
        if not data.get('phone'):
            raise serializers.ValidationError({"phone": "Phone is required."})
        if not data.get('address'):
            raise serializers.ValidationError({"address": "Address is required."})
        return data

class InvoiceItemSerializer(serializers.Serializer):
    description = serializers.CharField()
    hsn = serializers.CharField()
    sku = serializers.CharField()
    qty = serializers.IntegerField()
    unitPrice = serializers.FloatField()
    unitDisc = serializers.FloatField()
    taxableValue = serializers.FloatField()
    igst = serializers.FloatField()
    total = serializers.FloatField()

class InvoiceSerializer(serializers.ModelSerializer):
    order_items = OrderItemSerializer(many=True, source='order_items', read_only=True)
    soldBy = serializers.SerializerMethodField()
    deliveredTo = serializers.SerializerMethodField()
    items = serializers.SerializerMethodField()
    netTotal = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = ['soldBy', 'deliveredTo', 'items', 'netTotal']

    def get_soldBy(self, obj):
        return {
            'company': 'Favobliss Infotech Pvt Ltd',
            'address': '246/59, EAST SCHOOL BLOCK, NEAR ALLAH COLONY MANDAWALI, East Delhi, Delhi 110092',
            'city': 'Delhi',
            'state': 'Delhi',
            'country': 'India',
            'stateCode': '07',
            'phone': '8920466675',
            'gstin': '07AACCF6639H1ZI',
            'invoiceNo': obj.invoice_number or 'Pending',
            'invoiceDate': obj.updated_at.strftime('%Y-%m-%d'),
            'orderNo': obj.order_number or 'Pending',
            'orderDate': obj.created_at.strftime('%Y-%m-%d'),
        }

    def get_deliveredTo(self, obj):
        return {
            'name': obj.customer_name or 'Unknown Customer',
            'address': obj.address or '',
            'city': 'Delhi' if obj.zip_code else '',
            'state': 'Delhi' if obj.zip_code else '',
            'country': 'India',
            'stateCode': '07' if obj.zip_code else '',
            'paymentMethod': 'Prepaid' if obj.is_paid else 'Cash on Delivery',
            'shippedBy': 'Delhivery Surface 5kg',
            'awbNo': '1504863793810',
            'waybillNo': '',
        }

    def get_items(self, obj):
        return [
            {
                'description': item.name or item.variant.name or 'Unknown Product',
                'hsn': item.variant.hsn or 'N/A',
                'sku': item.variant.sku or 'N/A',
                'qty': item.quantity,
                'unitPrice': item.price - (item.price * item.variant.tax / 100) if item.variant.tax else item.price,
                'unitDisc': 0,
                'taxableValue': (item.price - (item.price * item.variant.tax / 100) if item.variant.tax else item.price) * item.quantity,
                'igst': item.price * (item.variant.tax / 100) if item.variant.tax else 0,
                'total': ((item.price - (item.price * item.variant.tax / 100) if item.variant.tax else item.price) * item.quantity) + (item.price * (item.variant.tax / 100) if item.variant.tax else 0)
            }
            for item in obj.order_items.all()
        ]

    def get_netTotal(self, obj):
        return sum(item.price * item.quantity for item in obj.order_items.all())