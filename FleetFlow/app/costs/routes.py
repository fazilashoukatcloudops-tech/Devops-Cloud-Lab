from . import costs_bp


@costs_bp.get("/")
def list_costs():
    return "Costs list — coming soon"


@costs_bp.get("/new")
def new_cost():
    return "New Expense form — coming soon"


@costs_bp.get("/report")
def report():
    return "Margin report — coming soon"
