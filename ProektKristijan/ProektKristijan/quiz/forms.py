"""Forms for the quiz application.

Includes a user registration form extending Django's built‑in
``UserCreationForm``. Additional fields can be added here as needed.
"""

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model


class SignUpForm(UserCreationForm):
    """Custom sign‑up form asking for first/last name and optional email."""

    error_messages = {'password_mismatch': 'Лозинките не се совпаѓаат.'}

    first_name = forms.CharField(max_length=150, required=True, label="Име")
    last_name = forms.CharField(max_length=150, required=True, label="Презиме")
    email = forms.EmailField(
        required=False,
        label="Е-пошта (незадолжително)",
        help_text="Внеси валидна е-пошта ако сакаш.",
    )

    class Meta:
        model = get_user_model()
        fields = ("username", "first_name", "last_name", "email", "password1", "password2")
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'Корисничко име'
        self.fields['username'].help_text = 'Користи букви, бројки и знаци @/./+/-/_.'
        self.fields['password1'].label = 'Лозинка'
        self.fields['password2'].label = 'Потврди лозинка'
        self.fields['password1'].help_text = (
            '<ul class="mb-0 ps-3">'
            '<li>Лозинката не треба да биде премногу слична со твоите лични податоци.</li>'
            '<li>Лозинката мора да содржи најмалку 8 знаци.</li>'
            '<li>Лозинката не смее да биде премногу честа.</li>'
            '<li>Лозинката не смее да биде составена само од бројки.</li>'
            '</ul>'
        )
        self.fields['password2'].help_text = 'Внеси ја истата лозинка уште еднаш за потврда.'
        self.fields['password1'].widget.attrs.update({'class': 'form-control'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control'})

        # Translate common validation messages.
        for field_name in ('first_name', 'last_name', 'username', 'password1', 'password2'):
            field = self.fields[field_name]
            if 'required' in field.error_messages:
                field.error_messages['required'] = 'Ова поле е задолжително.'
        self.fields['email'].error_messages['invalid'] = 'Внеси валидна е-пошта.'
        self.fields['username'].error_messages['unique'] = 'Ова корисничко име веќе постои.'
