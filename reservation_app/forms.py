from django import forms
from .models import Customer, TableCategory, Table, ReservationStatus, Reservation, Payment


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['first_name', 'last_name', 'email', 'phone']
        labels = {
            'first_name': 'First Name',
            'last_name': 'Last Name',
            'email': 'Email Address',
            'phone': 'Phone Number',
        }
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. John'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Doe'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'e.g. john.doe@example.com'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. +1234567890'}),
        }


class TableCategoryForm(forms.ModelForm):
    class Meta:
        model = TableCategory
        fields = ['name', 'description']
        labels = {
            'name': 'Category Name',
            'description': 'Description',
        }
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Outdoor / VIP / Booth'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Optional description...'}),
        }


class TableForm(forms.ModelForm):
    class Meta:
        model = Table
        fields = ['category', 'table_number', 'capacity', 'location', 'is_active']
        labels = {
            'category': 'Table Category',
            'table_number': 'Table Number / Identifier',
            'capacity': 'Guest Capacity',
            'location': 'Location / Section',
            'is_active': 'Is Active',
        }
        widgets = {
            'category': forms.Select(attrs={'class': 'form-control'}),
            'table_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. T-101'}),
            'capacity': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'placeholder': 'e.g. 4'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Main Dining Hall, Window side'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean_capacity(self):
        capacity = self.cleaned_data.get('capacity')
        if capacity is not None and capacity <= 0:
            raise forms.ValidationError('Table capacity must be at least 1.')
        return capacity


class ReservationStatusForm(forms.ModelForm):
    class Meta:
        model = ReservationStatus
        fields = ['name', 'description', 'is_active']
        labels = {
            'name': 'Status Name',
            'description': 'Description',
            'is_active': 'Is Active',
        }
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. PENDING, CONFIRMED'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Status description...'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ReservationForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = [
            'customer',
            'table',
            'reservation_date',
            'start_time',
            'end_time',
            'guests',
            'status',
            'notes',
        ]
        labels = {
            'customer': 'Customer',
            'table': 'Assigned Table',
            'reservation_date': 'Reservation Date',
            'start_time': 'Start Time',
            'end_time': 'End Time',
            'guests': 'Number of Guests',
            'status': 'Reservation Status',
            'notes': 'Special Notes / Requests',
        }
        widgets = {
            'customer': forms.Select(attrs={'class': 'form-control'}),
            'table': forms.Select(attrs={'class': 'form-control'}),
            'reservation_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'guests': forms.NumberInput(attrs={'class': 'form-control', 'type': 'number', 'min': 1}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Special requests, dietary preferences...'}),
        }

    def clean_guests(self):
        guests = self.cleaned_data.get('guests')
        if guests is not None and guests <= 0:
            raise forms.ValidationError('The number of guests must be a positive number (at least 1).')
        return guests

    def clean(self):
        cleaned_data = super().clean()
        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')
        table = cleaned_data.get('table')
        guests = cleaned_data.get('guests')

        if start_time and end_time:
            if end_time <= start_time:
                self.add_error('end_time', 'The reservation end time must be later than the start time.')

        if table and guests:
            if guests > table.capacity:
                self.add_error(
                    'guests',
                    f'The selected table ({table.table_number}) can only accommodate up to {table.capacity} guests.'
                )

        return cleaned_data


class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = [
            'reservation',
            'amount',
            'payment_method',
            'payment_status',
            'paid_at',
            'transaction_ref',
        ]
        labels = {
            'reservation': 'Reservation',
            'amount': 'Amount ($)',
            'payment_method': 'Payment Method',
            'payment_status': 'Payment Status',
            'paid_at': 'Payment Timestamp',
            'transaction_ref': 'Transaction Reference',
        }
        widgets = {
            'reservation': forms.Select(attrs={'class': 'form-control'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'payment_method': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Credit Card, Cash, GCash'}),
            'payment_status': forms.Select(attrs={'class': 'form-control'}),
            'paid_at': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'transaction_ref': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. TXN-123456'}),
        }

    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        if amount is not None and amount <= 0:
            raise forms.ValidationError('Payment amount must be greater than zero.')
        return amount
