from django.shortcuts import render,redirect
from django.contrib import messages
from .forms import BuildingForm, unitsForm, tenantForm
from .models import BuildingFiles, Building, Unit, Block, TenantR
from django.http import JsonResponse
from django.contrib.admin.views.decorators import staff_member_required

@staff_member_required(login_url="staff-login")
def buildingRegister(request):
    if request.method == "POST":
        file_images = request.FILES.getlist('images')
        file_documents = request.FILES.getlist('documents')
        form = BuildingForm(request.POST, request.FILES)
        if form.is_valid():
            building = form.save()
            
            blocks = request.POST.getlist('blocks[]')
            for block_name in blocks:
                 if block_name.strip():
                    Block.objects.create(building=building, block_name=block_name.strip())
            # Handle multiple images
            for f in file_images:
                BuildingFiles.objects.create(
                    building=building,
                    file=f,
                    file_type='image'
                )

            # Handle multiple documents
            for f in file_documents:
                BuildingFiles.objects.create(
                    building=building,
                    file=f,
                    file_type='document'
                )

            successMsg=messages.success(request, 'Building Registered Successfully')
            return redirect('propertyM:buildings')
        else:
             messages.error(request, 'Form is not valid')
    else:
        form = BuildingForm()

    return render(request, 'buildings/buildingR.html', {"form": form})

@staff_member_required(login_url="staff-login")
def buildingList(request):
      Buildings = Building.objects.all().prefetch_related('files')
      return render(request, 'buildings/buildingT.html', {'Buildings': Buildings})

@staff_member_required(login_url="staff-login")
def unitRegister(request):
    form = unitsForm(request.POST or None)
    form.fields['building'].queryset = Building.objects.all()
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('propertyM:unitsList')  # Refresh or redirect to success page
    return render(request, 'buildings/unitsR.html', {'form': form})

@staff_member_required(login_url="staff-login")
def unitsList(request):
      Units = Unit.objects.select_related('building','block').all()
      return render(request, 'buildings/unitsT.html', {'Units': Units})
@staff_member_required(login_url="staff-login")
def get_blocks_by_building(request):
    building_id = request.GET.get('building_id')
    blocks = Block.objects.filter(building_id=building_id)
    data = [{'id': b.id, 'block_name': b.block_name} for b in blocks]
    return JsonResponse(data, safe=False)

@staff_member_required(login_url="staff-login")
def get_units_by_building(request):
    building_id = request.GET.get('building_id')
    units = Unit.objects.filter(building_id=building_id)
    data = [{'id': u.id, 'unit_name': u.unit_name} for u in units]
    return JsonResponse(data, safe=False)


@staff_member_required(login_url="staff-login")
def get_building(request):
    building_id = request.GET.get('building_id')
    building = Building.objects.get(id=building_id)
    return JsonResponse({'building_id': building.id, 'commission': str(building.commission), 'building_name': building.building_name})
    
@staff_member_required(login_url="staff-login")
def get_unit(request):
    unit_id = request.GET.get('unit_id')
    unit = Unit.objects.get(id=unit_id)
    return JsonResponse({'unit_id': unit.id, 'rent_amount': str(unit.rent_amount), 'block': str(unit.block)}) 

@staff_member_required(login_url="staff-login")
def tenantRegister(request):
      form = tenantForm(request.POST or None)
      form.fields['unit'].queryset = Unit.objects.all()
      if request.method == 'POST' and form.is_valid():
            form.save()
            return redirect('propertyM:unitsList')
      return render(request, 'buildings/tenantsR.html', {'form': form})

@staff_member_required(login_url="staff-login")
def tenantList(request):
      Tenants = TenantR.objects.select_related('unit').all()
      return render(request, 'buildings/tenantsT.html', {'Tenants': Tenants})

@staff_member_required(login_url="staff-login")
def ownerRegister(request):
      return render(request, 'buildings/ownerR.html')

@staff_member_required(login_url="staff-login")
def rentPayment(request):
      return render(request, 'buildings/rentPayment.html')

@staff_member_required(login_url="staff-login")
def expenses(request):
      return render(request, 'buildings/expenses.html')

