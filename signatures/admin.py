from django.contrib import admin
from .models import Employee, Signature, CampaignSettings
from import_export import resources
from import_export.admin import ImportExportModelAdmin


class EmployeeResource(resources.ModelResource):
    class Meta:
        model = Employee
        fields = ('personnel_id', 'full_name', 'department', 'phone_number', 'is_active')
        import_id_fields = ('personnel_id',)

@admin.register(Employee)
class EmployeeAdmin(ImportExportModelAdmin):
    resource_class = EmployeeResource
    list_display = ('personnel_id', 'full_name', 'department', 'is_active')
    search_fields = ('personnel_id', 'full_name')
    list_filter = ('department', 'is_active')

@admin.register(Signature)
class SignatureAdmin(admin.ModelAdmin):
    list_display = ('employee', 'created_at')
    search_fields = ('employee__personnel_id', 'employee__full_name')
    list_filter = ('employee__department',)
    readonly_fields = ('created_at', 'signature_image')

    def signature_image_preview(self, obj):
        if obj.signature_image:
            return f'<img src="{obj.signature_image}" style="max-height: 100px;" />'
        return '—'
    signature_image_preview.allow_tags = True

@admin.register(CampaignSettings)
class CampaignSettingsAdmin(admin.ModelAdmin):
    list_display = ('title', 'threshold', 'is_sent')
    readonly_fields = ('sent_at',)