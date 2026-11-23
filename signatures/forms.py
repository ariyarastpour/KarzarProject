from django import forms

class PersonnelVerificationForm(forms.Form):
    personnel_id = forms.CharField(
        max_length=20, 
        label="شماره پرسنلی",
        widget=forms.TextInput(attrs={'placeholder': 'مثلاً 12345', 'class': 'w-full border border-gray-300 rounded-xl p-3 focus:ring-2 focus:ring-blue-500'})
    )

class OTPVerificationForm(forms.Form):
    otp = forms.CharField(
        max_length=6, 
        label="کد تأیید",
        widget=forms.TextInput(attrs={'placeholder': 'مثلاً 123456', 'class': 'w-full text-center text-2xl tracking-widest border border-gray-300 rounded-xl p-3 focus:ring-2 focus:ring-blue-500 font-mono'})
    )

class SignatureForm(forms.Form):
    reason = forms.CharField(
        required=False,
        max_length=200,
        label="دلیل حمایت (اختیاری)",
        widget=forms.Textarea(attrs={'rows': 3, 'placeholder': 'چرا از این درخواست حمایت می‌کنید؟', 'class': 'w-full border border-gray-300 rounded-xl p-3 focus:ring-2 focus:ring-blue-500'})
    )
    signature_data = forms.CharField(widget=forms.HiddenInput())