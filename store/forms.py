from django import forms


class CheckoutForm(forms.Form):
    customer_name = forms.CharField(
        label="Full Name",
        max_length=120,
        widget=forms.TextInput(
            attrs={
                "placeholder": "e.g. Ayesha Khan",
                "autocomplete": "name",
                "class": "form-input",
            }
        ),
    )
    phone = forms.CharField(
        label="Phone Number",
        max_length=30,
        widget=forms.TextInput(
            attrs={
                "placeholder": "e.g. 0300-1234567",
                "autocomplete": "tel",
                "inputmode": "tel",
                "class": "form-input",
            }
        ),
    )
    address = forms.CharField(
        label="Delivery Address",
        widget=forms.Textarea(
            attrs={
                "placeholder": "House / Street, Area, City",
                "rows": 3,
                "autocomplete": "street-address",
                "class": "form-input form-textarea",
            }
        ),
    )

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        digits = "".join(ch for ch in phone if ch.isdigit())
        if len(digits) < 10:
            raise forms.ValidationError("Please enter a valid phone number (at least 10 digits).")
        return phone

    def clean_customer_name(self):
        name = self.cleaned_data["customer_name"].strip()
        if len(name) < 2:
            raise forms.ValidationError("Please enter your full name.")
        return name

    def clean_address(self):
        address = self.cleaned_data["address"].strip()
        if len(address) < 8:
            raise forms.ValidationError("Please enter your complete delivery address including city.")
        return address
