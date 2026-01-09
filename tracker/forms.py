from django import forms
from .models import Transaction, Category, TYPE_CHOICES
from django.contrib.auth.models import User

class LoginForm(forms.Form):
    username = forms.CharField(max_length=150)
    pin = forms.CharField(max_length=6, widget=forms.PasswordInput)

# ✅ FIX: Explicitly define 'category' as ModelChoiceField
# This ensures the form links to the Category model (for dynamic add/delete)
# and allows the 'queryset' update in views.py to work correctly.
class TransactionForm(forms.ModelForm):
    category = forms.ModelChoiceField(
        queryset=Category.objects.none(),
        widget=forms.Select(attrs={"class": "input"}),
        empty_label="Select Category"
    )

    class Meta:
        model = Transaction
        fields = ["date", "category", "amount", "notes", "type"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date", "class": "input"}),
            # Note: 'category' widget is handled in the field definition above
            "amount": forms.NumberInput(attrs={"step": "0.01", "class": "input"}),
            "notes": forms.TextInput(attrs={"class": "input"}),
            "type": forms.Select(attrs={"class": "input"}),
        }

FILTER_CHOICES = [
    ("all", "All time"),
    ("this_month", "This month"),
    ("last_month", "Last month"),
    ("custom", "Custom range"),
]

class FilterForm(forms.Form):
    period = forms.ChoiceField(choices=FILTER_CHOICES, initial="this_month")
    start_date = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    end_date = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))

# ADD THIS CLASS at the bottom of your forms.py
class RegisterForm(forms.Form):
    username = forms.CharField(max_length=150)
    email = forms.EmailField()
    pin = forms.CharField(max_length=6, widget=forms.PasswordInput)
    pin_confirm = forms.CharField(max_length=6, widget=forms.PasswordInput, label="Confirm PIN")
    
    def clean(self):
        cleaned_data = super().clean()
        pin = cleaned_data.get("pin")
        pin_confirm = cleaned_data.get("pin_confirm")
        if pin and pin_confirm and pin != pin_confirm:
            raise forms.ValidationError("PINs don't match")
        return cleaned_data