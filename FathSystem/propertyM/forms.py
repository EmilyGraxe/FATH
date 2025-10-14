from django import forms
from .models import Building, Unit, Block, TenantR


class BuildingForm(forms.ModelForm):
    class Meta:
        model = Building
        fields = ('__all__')

        widgets = {
            "use_type": forms.Select(choices=Building.USE_TYPE_CHOICES,
                attrs={"class": "form-control", "id":"selectize-tags"}),
            "description": forms.Select( choices=Building.DESCRIPTION_CHOICES,
                attrs={"class": "form-control", "id":"selectize-select"}),
            "building_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Add a name...","id":"simpleinput"}),
            "location": forms.TextInput(attrs={"class": "form-control", "id":"simpleinput","placeholder":"Add precise location..."}),
            "village": forms.TextInput(attrs={"class": "form-control", "placeholder": "Add precise location..."}),
            "floors": forms.NumberInput(attrs={"class": "form-control", "data-toggle":"touchspin"}),
            "units": forms.NumberInput(attrs={"class": "form-control","id":"simpleinput", "placeholder": "Add units"}),
            "amenities": forms.TextInput(attrs={"class":"selectize-close-btn" ,"value":"Security, Parking,Water, Electricity", "style": "width: 100%;height: 100px;"}),
            "owner": forms.TextInput(attrs={"class": "form-control", "placeholder": "Add owner's name","id":"simpleinput"}),
            "commission": forms.NumberInput(attrs={"class":"form-control", "placeholder": "Add Commissions","id":"simpleinput","required":"required"}),
            "maintenance_fee": forms.NumberInput(attrs={"class": "form-control", "placeholder": "Add Maintenance fee","id":"simpleinput"}),
            "status": forms.Select(choices=Building.STATUS_CHOICES,attrs={"class": "form-control", "id":"selectize-select", "style":"display:inline-block;margin-right: 1px"}),
            "notes": forms.Textarea(attrs={"class":"form-control", "rows": 5, "placeholder": "Add notes..."}),
        }


class unitsForm(forms.ModelForm):
    building_id_field = forms.CharField(widget=forms.NumberInput(attrs={"class": "form-control", "id":"building_id_field", "readonly":True}))
    commission_field = forms.CharField(widget=forms.NumberInput(attrs={"class": "form-control","id":"commission_field","readonly":True}))
    class Meta:
        model = Unit
        fields = ('__all__')

        widgets = {
            "building": forms.Select(attrs={"class": "form-control", "id":"building-select", "placeholder":"Select a building..."}),
            "unit_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Add unit name/number...","id":"simpleinput"}),
            "block": forms.Select(attrs={"class": "form-control", "placeholder": "Add wing name or number...","id":"block-select"}),
            "level": forms.TextInput(attrs={"class": "form-control", "placeholder": "Add floor/level name or number...","id":"simpleinput"}),
            "unit_type": forms.Select(attrs={"class": "form-control","id":"selectize-maximum","values":"Residential,Commercial,Mixed-use"}),
            "rent_amount": forms.NumberInput(attrs={"class": "form-control", "placeholder": "Enter Rent Amount...","id":"simpleinput"}),
            "status": forms.Select(choices=Unit.OCCUPANCY_CHOICES,attrs={"class": "form-control", "id":"selectize-select", "style":"display:inline-block;margin-right: 1px"}),
            "description": forms.Textarea(attrs={"class":"form-control", "rows": 5, "placeholder": "Add notes...","id":"example-textarea"}),
        }

class tenantForm(forms.ModelForm):
    rent_amount_field = forms.CharField(widget=forms.NumberInput(attrs={"id":"rent_amount_field",  "class":"form-control","readonly":True}))
    block_field = forms.CharField(widget=forms.TextInput(attrs={"id":"block_field",  "class":"form-control","readonly":True}))
    class Meta:
        model = TenantR
        fields = ('__all__')

        widgets = {
            "building": forms.Select(attrs={"class": "form-control", "id":"building-select"}),
            "unit": forms.Select(attrs={"class": "form-control", "id":"unit-select"}),
            "full_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Add tenant name...","id":"simpleinput"}),
            "gender": forms.Select(choices=TenantR.GENDER_CHOICES,attrs={"class": "form-control", "id":"selectize-select", "style":"display:inline-block;margin-right: 1px"}),
            "nationality":forms.TextInput(attrs={"class": "form-control","id":"simpleinput","required":True}),
            "national_id": forms.TextInput(attrs={"class": "form-control","id":"simpleinput", "required":True}),
            "marital_status": forms.Select(choices=TenantR.MARITAL_CHOICES,attrs={"class": "form-control", "name":"select" , "style":"display:inline-block;margin-right: 1px"}),
            "phone_number1": forms.TextInput(attrs={"class": "form-control", "placeholder": "Primary phone number","id":"simpleinput","required":"required", "style":"width: 220px;margin-left: 10px"}),
            "phone_number2": forms.TextInput(attrs={"class": "form-control", "placeholder": "Add a Secondary phoneNumber if any","id":"simpleinput","style":"width: 220px;margin-left: 10px"}),
            "email": forms.EmailInput(attrs={"class": "form-control","id":"simpleinput"}),
            "no_of_occupants": forms.NumberInput(attrs={"class":"form-control", "id":"customFile"}),
            "next_of_kin": forms.Textarea(attrs={"class":"form-control", "id":"example-textarea","rows":"5","placeholder": "Add notes..."}),
            "no_of_children": forms.NumberInput(attrs={"class":"form-control", "id":"customFile", "placeholder": "Add number of children if any..."}),
            "employment_status": forms.Select(choices=TenantR.EMPLOYMENT_CHOICES,attrs={"class": "form-control", "name":"select", "style":"display:inline-block;margin-right: 1px"}),
            "lease_start_date": forms.DateInput(attrs={"class": "form-control", "id":"simpleinput","style":"width: 220px;"}),
            "lease_end_date": forms.DateInput(attrs={"class": "form-control", "id":"simpleinput","style":"width: 220px;margin-left: 20px"}),
            "lease_duration": forms.NumberInput(attrs={"class": "form-control", "id":"simpleinput","style":"width: 220px;margin-left: 10px"}),
            "security_deposit":forms.NumberInput(attrs={"id":"simpleinput", "class":"form-control"}),
            "status": forms.Select(choices=TenantR.TENANT_STATUS_CHOICES,attrs={"class": "form-control", "id":"selectize-select", "style":"display:inline-block;margin-right: 1px"})

        }