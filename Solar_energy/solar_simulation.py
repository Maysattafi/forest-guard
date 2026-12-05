
def get_irradiance(weather):
    conditions = {
        "sunny": 900,
        "cloudy": 400,
        "rainy": 150,
        "night": 0
    }

    return conditions.get(weather, 0)


weather = "sunny"

irradiance = get_irradiance(weather)

print("Weather:", weather)
print("Solar irradiance:", irradiance, "W/m²")


def calculate_solar_power(irradiance, area, efficiency):
    power = irradiance * area * efficiency
    return power


area = 0.02
efficiency = 0.20

power = calculate_solar_power(
    irradiance, area, efficiency
)

print("Solar power:", power, "W")

