esp32_power = 0.5
sensors_power = 0.3

total_power = esp32_power + sensors_power

print("Total consumption:", total_power, "W")


battery_capacity = 20
battery_energy = 10

solar_power = 3.6
consumption_power = 0.8

duration = 1  # heure

solar_energy = solar_power * duration
consumed_energy = consumption_power * duration

battery_energy += solar_energy - consumed_energy

battery_energy = max(
    0,
    min(battery_energy, battery_capacity)
)

battery_percentage = (
    battery_energy / battery_capacity
) * 100

print("Battery energy:", battery_energy, "Wh")
print("Battery level:", battery_percentage, "%")

