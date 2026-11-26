from django import forms
from django.core.validators import RegexValidator

class PersonnelVerificationForm(forms.Form):
    personnel_id = forms.CharField(
        max_length=7, 
        min_length=7,
        label="شماره پرسنلی (۷ رقم)",
        validators=[
            RegexValidator(
                regex=r'^\d{7}$',
                message="شماره پرسنلی باید دقیقاً ۷ رقم عددی باشد.",
                code='invalid_personnel_id'
            )
        ],
        widget=forms.TextInput(attrs={
            'placeholder': 'مثلاً 1234567', 
            'class': 'w-full border border-gray-300 rounded-xl p-3 focus:ring-2 focus:ring-blue-500 text-center text-lg font-bold tracking-widest',
            'maxlength': '7',
            'oninput': 'this.value = this.value.replace(/[^0-9]/g, "").slice(0, 7);'
        })
    )
    
    full_name = forms.CharField(
        max_length=150, 
        label="نام و نام خانوادگی",
        required=False, # اگر کارمند قبلا در سیستم باشد، اجباری نیست
        widget=forms.TextInput(attrs={
            'placeholder': 'مثلاً علی رضایی', 
            'class': 'w-full border border-gray-300 rounded-xl p-3 focus:ring-2 focus:ring-blue-500'
        })
    )
    
    department = forms.CharField(
        max_length=100, 
        label="دپارتمان / قسمت شغلی",
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'مثلاً خط تولید، فنی و مهندسی', 
            'class': 'w-full border border-gray-300 rounded-xl p-3 focus:ring-2 focus:ring-blue-500'
        })
    )
    
    phone_number = forms.CharField(
        max_length=11, 
        min_length=11,
        label="شماره موبایل (۱۱ رقم)",
        required=False,
        validators=[
            RegexValidator(
                regex=r'^09\d{9}$',
                message="شماره موبایل باید با 09 شروع شده و ۱۱ رقم باشد.",
                code='invalid_phone'
            )
        ],
        widget=forms.TextInput(attrs={
            'placeholder': '09123456789', 
            'class': 'w-full border border-gray-300 rounded-xl p-3 focus:ring-2 focus:ring-blue-500 text-center tracking-widest',
            'maxlength': '11',
            'oninput': 'this.value = this.value.replace(/[^0-9]/g, "").slice(0, 11);'
        })
    )

    email = forms.EmailField(
        required=True,
        label="ایمیل سازمانی",
        widget=forms.EmailInput(attrs={
            'placeholder': 'name@foolad.com', 
            'class': 'w-full border border-gray-300 rounded-xl p-3 focus:ring-2 focus:ring-blue-500 text-center'
        })
    )
class OTPVerificationForm(forms.Form):
    otp = forms.CharField(
        max_length=6, 
        label="کد تأیید ایمیل",
        widget=forms.TextInput(attrs={
            'placeholder': 'مثلاً 123456', 
            'class': 'w-full text-center text-2xl tracking-widest border border-gray-300 rounded-xl p-3 focus:ring-2 focus:ring-blue-500 font-mono'
        })
    )

class SignatureForm(forms.Form):
    reason = forms.CharField(
        required=False,
        max_length=200,
        label="دلیل حمایت (اختیاری)",
        widget=forms.Textarea(attrs={
            'rows': 3, 
            'placeholder': 'چرا از این درخواست حمایت می‌کنید؟', 
            'class': 'w-full border border-gray-300 rounded-xl p-3 focus:ring-2 focus:ring-blue-500'
        })
    )
    signature_data = forms.CharField(widget=forms.HiddenInput())