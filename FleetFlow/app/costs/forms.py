from flask_wtf import FlaskForm
from wtforms import SelectField, FloatField, SubmitField
from wtforms.validators import DataRequired, NumberRange


class ExpenseForm(FlaskForm):
    category = SelectField("Category", choices=[
        ("fuel", "Fuel"),
        ("toll", "Toll"),
        ("maintenance", "Maintenance"),
    ])
    amount = FloatField("Amount (Rs)", validators=[DataRequired(), NumberRange(min=1)])
    truck_id = SelectField("Truck", coerce=int)
    trip_id = SelectField("Trip (optional)", coerce=int)
    submit = SubmitField("Save expense")
