
def get_energy_mode(battery_percentage):

    if battery_percentage >= 80:
        return "NORMAL"

    elif battery_percentage >= 50:
        return "ENERGY SAVING"

    elif battery_percentage >= 20:
        return "LOW POWER"

    else:
        return "CRITICAL"


battery = 35

mode = get_energy_mode(battery)

print("Battery:", battery, "%")
print("Energy mode:", mode)
