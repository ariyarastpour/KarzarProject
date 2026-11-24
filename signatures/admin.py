from django.contrib import admin
from django.utils.html import format_html
from .models import Employee, Signature, CampaignSettings
from import_export import resources
from import_export.admin import ImportExportModelAdmin

# ==========================================
# تنظیمات عنوان پنل ادمین (برای زیبایی بیشتر)
# ==========================================
admin.site.site_header = "سامانه مدیریت کارزار فولاد"
admin.site.site_title = "پنل مدیریت فولاد"
admin.site.index_title = "به پنل مدیریت خوش آمدید"

# ==========================================
# ۱. بخش کارکنان
# ==========================================
class EmployeeResource(resources.ModelResource):
    class Meta:
        model = Employee
        fields = ('personnel_id', 'full_name', 'department', 'phone_number', 'is_active')
        import_id_fields = ('personnel_id',)
        export_order = ('personnel_id', 'full_name', 'department', 'phone_number', 'is_active')

@admin.register(Employee)
class EmployeeAdmin(ImportExportModelAdmin):
    resource_class = EmployeeResource
    list_display = ('personnel_id', 'full_name', 'department', 'phone_number', 'is_active')
    search_fields = ('personnel_id', 'full_name', 'phone_number')
    list_filter = ('department', 'is_active')
    list_per_page = 20
    verbose_name = "کارمند"
    verbose_name_plural = "لیست کارکنان"


# ==========================================
# ۲. بخش امضاها
# ==========================================
@admin.register(Signature)
class SignatureAdmin(admin.ModelAdmin):
    list_display = ('get_personnel_id', 'get_full_name', 'get_department', 'get_signature_preview', 'created_at')
    search_fields = ('employee__personnel_id', 'employee__full_name')
    list_filter = ('employee__department', 'created_at')
    readonly_fields = ('created_at', 'get_signature_preview', 'employee', 'reason')
    list_per_page = 20

    def get_signature_preview(self, obj):
        if obj.signature_image:
            return format_html('<img src="{}" style="height: 40px; border-radius: 4px; border: 1px solid #ccc;" />', obj.signature_image)
        return "بدون تصویر"
    get_signature_preview.short_description = "تصویر امضا"

    def get_personnel_id(self, obj):
        return obj.employee.personnel_id
    get_personnel_id.short_description = "شماره پرسنلی"

    def get_full_name(self, obj):
        return obj.employee.full_name
    get_full_name.short_description = "نام و نام خانوادگی"

    def get_department(self, obj):
        return obj.employee.department
    get_department.short_description = "دپارتمان"


# ==========================================
# ۳. بخش تنظیمات کارزار
# ==========================================
@admin.register(CampaignSettings)
class CampaignSettingsAdmin(admin.ModelAdmin):
    list_display = ('title', 'threshold', 'is_sent', 'sent_at')
    readonly_fields = ('sent_at',)
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('title', 'request_text', 'threshold', 'ceo_email')
        }),
        ('وضعیت ارسال', {
            'fields': ('is_sent', 'sent_at'),
            'classes': ('collapse',),
        }),
    )