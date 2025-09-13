from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.contrib.postgres.fields import ArrayField
import uuid

# Enums as choices
MEDIA_TYPE_CHOICES = [
    ('IMAGE', 'IMAGE'),
    ('VIDEO', 'VIDEO'),
]

ORDER_STATUS_CHOICES = [
    ('PENDING', 'PENDING'),
    ('PROCESSING', 'PROCESSING'),
    ('SHIPPED', 'SHIPPED'),
    ('OUTOFDELIVERY', 'OUTOFDELIVERY'),
    ('DELIVERED', 'DELIVERED'),
    ('CANCELLED', 'CANCELLED'),
    ('RETURNED', 'RETURNED'),
    ('REFUNDED', 'REFUNDED'),
]

class CustomUserManager(BaseUserManager):
    def create_user(self, username, email, password=None, **extra_fields):
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(username=username, email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(username, email, password, **extra_fields)

class User(AbstractBaseUser, PermissionsMixin):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=255, null=True, blank=True)
    email_verified = models.DateTimeField(null=True, blank=True)
    image = models.CharField(max_length=255, null=True, blank=True)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(auto_now_add=True)

    objects = CustomUserManager()

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['email']

    class Meta:
        db_table = 'user'

class Account(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='accounts')
    type = models.CharField(max_length=255)
    provider = models.CharField(max_length=255)
    provider_account_id = models.CharField(max_length=255)
    refresh_token = models.TextField(null=True, blank=True)
    access_token = models.TextField(null=True, blank=True)
    expires_at = models.IntegerField(null=True, blank=True)
    token_type = models.CharField(max_length=255, null=True, blank=True)
    scope = models.CharField(max_length=255, null=True, blank=True)
    id_token = models.TextField(null=True, blank=True)
    session_state = models.CharField(max_length=255, null=True, blank=True)

    class Meta:
        unique_together = ('provider', 'provider_account_id')
        db_table = 'account'

class VerificationToken(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.CharField(max_length=255)
    token = models.CharField(max_length=255, unique=True)
    expires = models.DateTimeField()

    class Meta:
        unique_together = ('email', 'token')
        db_table = 'verification_token'

class PasswordResetToken(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.CharField(max_length=255)
    token = models.CharField(max_length=255, unique=True)
    expires = models.DateTimeField()

    class Meta:
        unique_together = ('email', 'token')
        db_table = 'password_reset_token'

class Store(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='stores')  # Assuming userId references User.id
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Relations like categories, etc., are reverse relations

    class Meta:
        db_table = 'store'

class LocationGroup(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='location_groups')
    name = models.CharField(max_length=255)
    is_cod_available = models.BooleanField(default=False)
    is_express_delivery = models.BooleanField(default=False, null=True)
    delivery_days = models.IntegerField(default=1, null=True)
    express_delivery_text = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'location_group'
        indexes = [
            models.Index(fields=['store']),
        ]

class Location(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='locations')
    location_group = models.ForeignKey(LocationGroup, on_delete=models.CASCADE, related_name='locations', null=True)
    pincode = models.CharField(max_length=255, unique=True)
    city = models.CharField(max_length=255)
    state = models.CharField(max_length=255)
    country = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'location'
        unique_together = ('store', 'pincode', 'city', 'state', 'country')
        indexes = [
            models.Index(fields=['store', 'location_group']),
        ]

class VariantPrice(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    variant = models.ForeignKey('Variant', on_delete=models.CASCADE, related_name='variant_prices')
    location_group = models.ForeignKey(LocationGroup, on_delete=models.CASCADE, related_name='variant_prices')
    price = models.IntegerField(default=0)
    mrp = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'variant_price'
        unique_together = ('variant', 'location_group')

class SpecificationGroup(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='specification_groups')
    name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'specification_group'
        indexes = [
            models.Index(fields=['store']),
        ]

class SpecificationField(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='specification_fields')
    group = models.ForeignKey(SpecificationGroup, on_delete=models.CASCADE, related_name='specification_fields')
    name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'specification_field'
        indexes = [
            models.Index(fields=['store', 'group']),
        ]

class VariantSpecification(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    variant = models.ForeignKey('Variant', on_delete=models.CASCADE, related_name='variant_specifications')
    specification_field = models.ForeignKey(SpecificationField, on_delete=models.CASCADE, related_name='variant_specifications')
    value = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'variant_specification'
        indexes = [
            models.Index(fields=['variant', 'specification_field']),
        ]

class Category(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='categories')
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    banner_image = models.CharField(max_length=255)
    landing_page_banner = models.CharField(max_length=255, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'category'
        indexes = [
            models.Index(fields=['store']),
        ]

class SubCategory(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='sub_categories')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='sub_categories')
    parent = models.ForeignKey('self', on_delete=models.DO_NOTHING, related_name='child_sub_categories', null=True, blank=True)
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=255)
    banner_image = models.CharField(max_length=255)
    description = models.TextField(null=True, blank=True)
    review_categories = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    icon = models.CharField(max_length=255, null=True, blank=True)

    class Meta:
        db_table = 'sub_category'
        indexes = [
            models.Index(fields=['store', 'category', 'parent']),
        ]

class Size(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='sizes')
    name = models.CharField(max_length=255)
    value = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'size'
        indexes = [
            models.Index(fields=['store']),
        ]

class Color(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='colors')
    name = models.CharField(max_length=255)
    value = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'color'
        indexes = [
            models.Index(fields=['store']),
        ]

class Brand(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='brands')
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    banner_image = models.CharField(max_length=255)
    description = models.TextField(null=True, blank=True)
    card_image = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'brand'
        indexes = [
            models.Index(fields=['store']),
        ]

class Product(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='products')
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products', null=True, blank=True)
    sub_category = models.ForeignKey(SubCategory, on_delete=models.SET_NULL, related_name='products', null=True, blank=True)
    brand = models.ForeignKey(Brand, on_delete=models.SET_NULL, related_name='products', null=True, blank=True)
    size_and_fit = ArrayField(models.TextField(), default=list)
    material_and_care = ArrayField(models.TextField(), default=list)
    enabled_features = ArrayField(models.CharField(max_length=255), default=list)
    express_delivery = models.BooleanField(default=False)
    warranty = models.CharField(max_length=255, null=True, blank=True)
    is_featured = models.BooleanField(default=False)
    is_archieved = models.BooleanField(default=False)
    is_new_arrival = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'product'
        indexes = [
            models.Index(fields=['category', 'sub_category', 'store', 'brand']),
        ]

class Review(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    user_name = models.CharField(max_length=255)
    user_id = models.CharField(max_length=255)  # Assuming string ID from User
    rating = models.IntegerField()
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'review'
        indexes = [
            models.Index(fields=['product']),
        ]

class ReviewCategoryRating(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name='category_ratings')
    category_name = models.CharField(max_length=255)
    rating = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'review_category_rating'
        indexes = [
            models.Index(fields=['review']),
        ]

class ReviewImage(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name='images')
    url = models.CharField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'review_image'
        indexes = [
            models.Index(fields=['review']),
        ]

class ReviewVideo(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name='videos')
    url = models.CharField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'review_video'
        indexes = [
            models.Index(fields=['review']),
        ]

class Order(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='orders')
    is_paid = models.BooleanField(default=False)
    phone = models.CharField(max_length=255, default='')
    address = models.CharField(max_length=255, default='')
    order_number = models.CharField(max_length=255, unique=True, null=True)
    invoice_number = models.CharField(max_length=255, unique=True, null=True)
    discount = models.FloatField(default=0)
    is_completed = models.BooleanField(default=False)
    gst_number = models.CharField(max_length=255, null=True, blank=True)
    status = models.CharField(max_length=20, choices=ORDER_STATUS_CHOICES, default='PENDING')
    estimated_delivery_days = models.IntegerField(default=3, null=True)
    customer_id = models.CharField(max_length=255, null=True, blank=True)
    customer_name = models.CharField(max_length=255, null=True, blank=True)
    customer_email = models.CharField(max_length=255, null=True, blank=True)
    zip_code = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'order'
        indexes = [
            models.Index(fields=['store']),
        ]

class OrderItem(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='order_items')
    quantity = models.IntegerField(default=1)
    price = models.FloatField(default=0)
    mrp = models.FloatField(default=0)
    name = models.CharField(max_length=255, null=True, blank=True)
    variant = models.ForeignKey('Variant', on_delete=models.CASCADE, related_name='order_items')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'order_item'
        indexes = [
            models.Index(fields=['order']),
        ]

class Variant(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='variants')
    size = models.ForeignKey(Size, on_delete=models.SET_NULL, related_name='variants', null=True, blank=True)
    color = models.ForeignKey(Color, on_delete=models.SET_NULL, related_name='variants', null=True, blank=True)
    stock = models.IntegerField(default=0)
    sku = models.CharField(max_length=255, unique=True, null=True)
    hsn = models.CharField(max_length=255, unique=True, null=True)
    tax = models.FloatField(default=0, null=True)
    gst_in = models.CharField(max_length=255, null=True, blank=True)
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    about = models.TextField(null=True, blank=True)
    description = models.TextField()
    meta_title = models.CharField(max_length=255, null=True, blank=True)
    meta_description = models.TextField(null=True, blank=True)
    meta_keywords = ArrayField(models.CharField(max_length=255), default=list)
    open_graph_image = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'variant'
        indexes = [
            models.Index(fields=['product', 'size', 'color']),
        ]

class VariantImage(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    variant = models.ForeignKey(Variant, on_delete=models.CASCADE, related_name='images')
    url = models.CharField(max_length=500)
    media_type = models.CharField(max_length=10, choices=MEDIA_TYPE_CHOICES, default='IMAGE')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'variant_image'
        indexes = [
            models.Index(fields=['variant']),
        ]

class Coupon(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='coupons')
    code = models.CharField(max_length=255, unique=True)
    value = models.FloatField()
    start_date = models.DateTimeField()
    expiry_date = models.DateTimeField()
    usage_per_user = models.IntegerField(default=1)
    used_count = models.IntegerField(default=0)
    description = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'coupon'
        indexes = [
            models.Index(fields=['store']),
        ]

class CouponProduct(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    coupon = models.ForeignKey(Coupon, on_delete=models.CASCADE, related_name='products')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='coupons')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'coupon_product'
        indexes = [
            models.Index(fields=['coupon', 'product']),
        ]

class CouponUser(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    coupon = models.ForeignKey(Coupon, on_delete=models.CASCADE, related_name='used_by')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='used_coupons')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'coupon_user'
        indexes = [
            models.Index(fields=['coupon', 'user']),
        ]