from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone

class Building(models.Model):
    USE_TYPE_CHOICES = [
        ('Commercial', 'Commercial'),
        ('Mixed-use', 'Mixed-use'),
        ('Residential', 'Residential'),
    ]

    DESCRIPTION_CHOICES = [
        ('Apartment', 'Apartment'),
        ('Office', 'Office'),
        ('Rentals', 'Rentals'),
        ('Shops', 'Shops'),
        ('Other', 'Other'),
    ]

    STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Disabled', 'Disabled'),
        ('Under Maintenance', 'Under Maintenance'),
        ('Vacant', 'Vacant'),
    ]

    use_type = models.CharField(max_length=50, choices=USE_TYPE_CHOICES)
    description = models.CharField(max_length=50, choices=DESCRIPTION_CHOICES)
    building_name = models.CharField(max_length=100)
    location = models.CharField(max_length=200, blank=True, null=True)
    village = models.CharField(max_length=100, blank=True, null=True)
    floors = models.PositiveIntegerField(default=1)
    units = models.PositiveIntegerField(default=1)
    amenities = models.TextField(blank=True, null=True)
    owner = models.CharField(max_length=100)
    commission = models.DecimalField(max_digits=5, decimal_places=2)
    maintenance_fee = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    status = models.CharField( choices=STATUS_CHOICES, default='Active')
    notes = models.TextField(blank=True, null=True)
    date_registered = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.building_name

class BuildingFiles(models.Model):
    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name='files')
    file = models.FileField(upload_to="building_files/")
    file_type = models.CharField(max_length=50, choices=[('image', 'Image'), ('document', 'Document')])

    def __str__(self):
        return f"{self.file_type} : {self.file.name}"
    
class Block(models.Model):
    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name='blocks')
    block_name = models.CharField(max_length=100)

    def __str__(self):
        return self.block_name

class Unit(models.Model):
    OCCUPANCY_CHOICES = [
        ('Occupied', 'Occupied'),
        ('Vacant', 'Vacant'),
        ('Reserved', 'Reserved'),
    ]
    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name='building_units')
    block = models.ForeignKey(Block, on_delete=models.CASCADE, related_name='block_units', blank=True, null=True)
    unit_name = models.CharField(max_length=100)
    level = models.PositiveIntegerField(blank=True, null=True)
    unit_type = models.CharField(max_length=50, choices=[('Residential', 'Residential'), ('Commercial', 'Commercial'), ('Mixed-use', 'Mixed-use')])
    rent_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=50, choices=OCCUPANCY_CHOICES, default='Vacant')
    description = models.TextField(blank=True, null=True)
    date_registered = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.unit_name
    
class TenantR(models.Model):
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
    ]
    MARITAL_CHOICES = [
        ('Single', 'Single'),
        ('Married', 'Married'),
        ('Divorced', 'Divorced'),
        ('Widowed', 'Widowed'),
    ]
    EMPLOYMENT_CHOICES = [
        ('Employed', 'Employed'),
        ('Self-Employed', 'Self-Employed'),
        ('Unemployed', 'Unemployed'),
    ]
    TENANT_STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Suspended', 'Suspended'),
        ('Archived', 'Archived'),
    ]
    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name='building_tenant')
    unit = models.ForeignKey(Unit, on_delete=models.CASCADE, related_name='unit_tenants')
    full_name = models.CharField(max_length=100)
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES)
    nationality = models.CharField(max_length=100)
    national_id = models.CharField(max_length=50)
    marital_status = models.CharField(max_length=20, choices=MARITAL_CHOICES)
    phone_number1 = models.CharField(max_length=20)
    phone_number2 = models.CharField(max_length=20, blank=True, null=True)
    email=models.EmailField()
    no_of_occupants = models.PositiveIntegerField()
    next_of_kin = models.CharField(max_length=100)
    no_of_children = models.PositiveIntegerField()
    employment_status = models.CharField(max_length=100, choices=EMPLOYMENT_CHOICES)
    lease_start_date = models.DateField()
    lease_end_date = models.DateField()
    lease_duration = models.PositiveIntegerField()
    security_deposit = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=TENANT_STATUS_CHOICES, default='Active')
    date_registered = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.full_name
    

class TenantFiles(models.Model):
    tenant = models.ForeignKey(TenantR, on_delete=models.CASCADE, related_name='tenant_files')
    national_id = models.FileField(upload_to="tenant_files/")
    profile_pic = models.FileField(upload_to="tenant_files/")
    lease_agreement = models.FileField(upload_to="tenant_files/")
    file_type = models.CharField(max_length=50, choices=[('image', 'Image'), ('document', 'Document')])

    def __str__(self):
        return f"{self.file_type} : {self.profile_pic.name}"


class PublicListing(models.Model):
    PURPOSE_CHOICES = [
        ("rent", "For rent"),
        ("sale", "For sale"),
    ]
    TYPE_CHOICES = [
        ("house", "House"),
        ("apartment", "Apartment"),
        ("land", "Land"),
        ("commercial", "Commercial"),
        ("other", "Other"),
    ]
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("published", "Published"),
        ("archived", "Archived"),
    ]
    PRICE_PERIOD_CHOICES = [
        ("month", "Per month"),
        ("total", "Total price"),
    ]

    title = models.CharField(max_length=160)
    description = models.TextField(blank=True)
    purpose = models.CharField(max_length=8, choices=PURPOSE_CHOICES)
    property_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    region = models.CharField(max_length=100)
    district = models.CharField(max_length=100)
    locality = models.CharField(max_length=120, blank=True)
    price_ugx = models.DecimalField(
        max_digits=14, decimal_places=0, validators=[MinValueValidator(0)]
    )
    price_period = models.CharField(
        max_length=8, choices=PRICE_PERIOD_CHOICES, default="total"
    )
    bedrooms = models.PositiveSmallIntegerField(blank=True, null=True)
    bathrooms = models.PositiveSmallIntegerField(blank=True, null=True)
    land_size_acres = models.DecimalField(
        max_digits=10, decimal_places=2, blank=True, null=True,
        validators=[MinValueValidator(0)],
    )
    amenities = models.TextField(blank=True)
    building = models.ForeignKey(
        Building, on_delete=models.SET_NULL, blank=True, null=True,
        related_name="public_listings",
    )
    unit = models.ForeignKey(
        Unit, on_delete=models.SET_NULL, blank=True, null=True,
        related_name="public_listings",
    )
    is_available = models.BooleanField(default=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="draft")
    published_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-published_at", "-created_at")

    def save(self, *args, **kwargs):
        if self.status == "published" and self.published_at is None:
            self.published_at = timezone.now()
        super().save(*args, **kwargs)

    def clean(self):
        from django.core.exceptions import ValidationError

        if self.purpose == "rent" and self.price_period != "month":
            raise ValidationError(
                {"price_period": "Rental prices must be entered per month."}
            )
        if self.purpose == "sale" and self.price_period != "total":
            raise ValidationError(
                {"price_period": "Sale prices must be entered as a total price."}
            )

    def __str__(self):
        return self.title


class Hotel(models.Model):
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("published", "Published"),
        ("archived", "Archived"),
    ]

    name = models.CharField(max_length=160)
    description = models.TextField(blank=True)
    region = models.CharField(max_length=100)
    district = models.CharField(max_length=100)
    locality = models.CharField(max_length=120, blank=True)
    address = models.CharField(max_length=200, blank=True)
    amenities = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="draft")
    published_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("name",)

    def save(self, *args, **kwargs):
        if self.status == "published" and self.published_at is None:
            self.published_at = timezone.now()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class HotelRoom(models.Model):
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name="rooms")
    name = models.CharField(max_length=120)
    max_guests = models.PositiveSmallIntegerField(default=2)
    nightly_price_ugx = models.DecimalField(
        max_digits=14, decimal_places=0, validators=[MinValueValidator(0)]
    )
    amenities = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ("nightly_price_ugx", "name")

    def __str__(self):
        return f"{self.hotel.name} - {self.name}"


class HotelBooking(models.Model):
    STATUS_CHOICES = [
        ("requested", "Awaiting confirmation"),
        ("confirmed", "Confirmed"),
        ("declined", "Declined"),
        ("cancelled", "Cancelled"),
    ]
    BLOCKING_STATUSES = ("requested", "confirmed")

    room = models.ForeignKey(
        HotelRoom, on_delete=models.PROTECT, related_name="bookings"
    )
    guest_name = models.CharField(max_length=120)
    phone_number = models.CharField(max_length=30)
    email = models.EmailField(blank=True)
    check_in = models.DateField()
    check_out = models.DateField()
    guest_count = models.PositiveSmallIntegerField()
    status = models.CharField(
        max_length=12, choices=STATUS_CHOICES, default="requested"
    )
    requested_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-requested_at",)

    def clean(self):
        from django.core.exceptions import ValidationError

        errors = {}
        if self.check_in and self.check_out and self.check_out <= self.check_in:
            errors["check_out"] = "Check-out must be after check-in."
        if self.check_in and self.check_in < timezone.localdate():
            errors["check_in"] = "Check-in must be today or later."
        if self.room_id and self.guest_count:
            if self.guest_count > self.room.max_guests:
                errors["guest_count"] = "This room cannot accommodate that many guests."
        if self.room_id and self.check_in and self.check_out:
            conflicts = HotelBooking.objects.filter(
                room_id=self.room_id,
                status__in=self.BLOCKING_STATUSES,
                check_in__lt=self.check_out,
                check_out__gt=self.check_in,
            )
            if self.pk:
                conflicts = conflicts.exclude(pk=self.pk)
            if conflicts.exists():
                errors["check_in"] = (
                    "This room already has a request or booking for those dates."
                )
        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return f"{self.guest_name} - {self.room} ({self.check_in})"