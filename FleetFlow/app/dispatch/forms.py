from flask_wtf import FlaskForm
from wtforms import StringField, FloatField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length, Optional, NumberRange


class TripForm(FlaskForm):
    origin = StringField("Origin", validators=[DataRequired(), Length(max=80)])
    destination = StringField("Destination", validators=[DataRequired(), Length(max=80)])
    container_code = StringField("Container", validators=[Optional(), Length(max=20)])
    revenue = FloatField("Revenue (Rs)", validators=[Optional(), NumberRange(min=0)])
    truck_id = SelectField("Truck", coerce=int)
    driver_id = SelectField("Driver", coerce=int)
    submit = SubmitField("Create trip")
