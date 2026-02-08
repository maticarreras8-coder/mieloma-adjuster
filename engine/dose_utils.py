def next_dose_level(current_dose, dose_levels):
    """
    Returns next lower dose level given current_dose.
    """
    if not current_dose or not dose_levels:
        return None

    try:
        idx = dose_levels.index(current_dose)
    except ValueError:
        return None

    if idx + 1 < len(dose_levels):
        return dose_levels[idx + 1]
    return None

