import django_filters
from .models import Listing

class ListingFilter(django_filters.FilterSet):
    price_min = django_filters.NumberFilter(field_name="price", lookup_expr="gte")
    price_max = django_filters.NumberFilter(field_name="price", lookup_expr="lte")
    rooms_min = django_filters.NumberFilter(field_name="rooms", lookup_expr="gte")
    rooms_max = django_filters.NumberFilter(field_name="rooms", lookup_expr="lte")
    city = django_filters.CharFilter(field_name="city", lookup_expr="icontains")
    district = django_filters.CharFilter(field_name="district", lookup_expr="icontains")
    housing_type = django_filters.CharFilter(field_name="housing_type", lookup_expr="iexact")

    class Meta:
        model = Listing
        fields = ['price_min','price_max','rooms_min','rooms_max','city','district','housing_type','active']
