import requests
from django.conf import settings
from .models import Employee

def fetch_employee_from_hr_api(personnel_id):
    """
    تلاش برای دریافت اطلاعات از API.
    اگر API در دسترس نبود یا کارمند پیدا نشد، None برمی‌گرداند.
    """
    api_url = getattr(settings, 'HR_API_URL', None)
    if not api_url:
        return None

    try:
        response = requests.get(f"{api_url}/{personnel_id}", timeout=3)
        if response.status_code == 200:
            return response.json()
    except requests.RequestException:
        pass
    
    return None

def get_employee_data(personnel_id):
    """
    این تابع تصمیم می‌گیرد اطلاعات را از کجا بگیرد.
    """
    api_data = fetch_employee_from_hr_api(personnel_id)
    if api_data:
        return api_data

    employee = Employee.objects.filter(personnel_id=personnel_id, is_active=True).first()
    if employee:
        return {
            'full_name': employee.full_name,
            'department': employee.department,
            'phone': employee.phone_number,
        }
    
    return None