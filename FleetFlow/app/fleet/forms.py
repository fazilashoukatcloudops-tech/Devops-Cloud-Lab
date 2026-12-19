from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, SelectField, SubmitField
from wtforms.validators import DataRequired, NumberRange, Length


class TruckForm(FlaskForm):
    plate = StringField("Plate", validators=[DataRequired(), Length(min=3, max=20)])
    capacity_tons = IntegerField("Capacity (tons)", validators=[DataRequired(), NumberRange(min=1, max=60)])
    status = SelectField("Status", choices=[
        ("available", "Available"),
        ("on_trip", "On trip"),
        ("maintenance", "Maintenance"),
    ])
    submit = SubmitField("Save truck")


class DriverForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired(), Length(min=2, max=80)])
    license_no = StringField("License no", validators=[DataRequired(), Length(min=3, max=40)])
    status = SelectField("Status", choices=[
        ("available", "Available"),
        ("busy", "Busy"),
    ])
    submit = SubmitField("Save driver")
