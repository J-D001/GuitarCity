import datetime
from flask_wtf import FlaskForm
from wtforms import TextAreaField, RadioField
from wtforms.fields import SubmitField, StringField
from wtforms.validators import InputRequired, Email, Length, EqualTo, Regexp, Optional

# form used in basket
class CheckoutForm(FlaskForm):
    firstname = StringField("First Name", validators=[InputRequired(), Length(min=2, max=50)])
    surname = StringField("Surname", validators=[InputRequired(), Length(min=2, max=50)])
    email = StringField("Email", validators=[InputRequired(), Email()])
    confirm_email = StringField("Confirm Email", validators=[InputRequired(), Email(), EqualTo('email', message='Emails must match.')])
    phone = StringField("Phone Number", validators=[InputRequired(), Regexp(r'^[\d\-\+\s]{7,15}$', message="Invalid phone number.")])
    ship_address_street = StringField("App/House Number and Street", validators=[InputRequired(), Length(min=2, max=50)])
    ship_address_city = StringField("City", validators=[InputRequired(), Length(min=2, max=50)])
    ship_address_state = StringField("State", validators=[InputRequired(), Length(min=2, max=50)])
    ship_address_postcode = StringField("Postcode", validators=[InputRequired(), Length(min=2, max=50)])
    ship_address_country = StringField("Country", validators=[InputRequired(), Length(min=2, max=50)])
    same_as_shipping = RadioField('Is your billing address the same as your shipping address?',
        choices=[('yes', 'Yes'), ('no', 'No')], default='yes')
    bill_address_street = StringField("App/House Number and Street", validators=[Optional(), Length(min=2, max=50)])
    bill_address_city = StringField("City", validators=[Optional(), Length(min=2, max=50)])
    bill_address_state = StringField("State", validators=[Optional(), Length(min=2, max=50)])
    bill_address_postcode = StringField("Postcode", validators=[Optional(), Length(min=2, max=50)])
    bill_address_country = StringField("Country", validators=[Optional(), Length(min=2, max=50)])
    payment_cc = StringField("Credit Card Number", validators=[InputRequired(), Regexp(r'^\d{13,19}$', 
        message="Please enter a valid credit card number (digits only).")])
    payment_name = StringField("Name", validators=[InputRequired(), Length(min=2, max=50)])
    expiry_date = StringField("Expiry Date", validators=[InputRequired(), Regexp(r'^(0[1-9]|1[0-2])\/(\d{2}|\d{4})$', message="Use format MM/YY.")])
    cvv = StringField("CVV", validators=[InputRequired(), Regexp(r'^\d{3,4}$', message="Enter a valid 3 or 4 digit CCV.")])
    submit = SubmitField("Review")


