from django.db import models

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