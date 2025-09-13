from django.contrib import admin
from .models import (
    User, Account, VerificationToken, PasswordResetToken, Store, LocationGroup, Location,
    VariantPrice, SpecificationGroup, SpecificationField, VariantSpecification, Category,
    SubCategory, Size, Color, Brand, Product, Review, ReviewCategoryRating, ReviewImage,
    ReviewVideo, Order, OrderItem, Variant, VariantImage, Coupon, CouponProduct, CouponUser
)

# Register all models
admin.site.register(User)
admin.site.register(Account)
admin.site.register(VerificationToken)
admin.site.register(PasswordResetToken)
admin.site.register(Store)
admin.site.register(LocationGroup)
admin.site.register(Location)
admin.site.register(VariantPrice)
admin.site.register(SpecificationGroup)
admin.site.register(SpecificationField)
admin.site.register(VariantSpecification)
admin.site.register(Category)
admin.site.register(SubCategory)
admin.site.register(Size)
admin.site.register(Color)
admin.site.register(Brand)
admin.site.register(Product)
admin.site.register(Review)
admin.site.register(ReviewCategoryRating)
admin.site.register(ReviewImage)
admin.site.register(ReviewVideo)
admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(Variant)
admin.site.register(VariantImage)
admin.site.register(Coupon)
admin.site.register(CouponProduct)
admin.site.register(CouponUser)
