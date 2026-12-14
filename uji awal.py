
import math

# PARAMETER FISIKA
I = 5.0             # Momen inersia (kg.m^2)
r = 0.2             # Jari-jari drum (m)
tau_motor = 250.0   # Torsi motor (N.m)
s0 = 0.1            # Panjang tali kendur (m)

# PERHITUNGAN FASE TALI KENDUR
alpha = tau_motor / I

t_tegang = math.sqrt(
    (2 * I * s0) / (r * tau_motor)
)

omega_tegang = alpha * t_tegang

energi_rotasi = 0.5 * I * omega_tegang**2

# MENAMPILKAN HASIL
print("=== SIMULASI AWAL SNATCH LIFT ===")

print(f"Percepatan sudut awal : {alpha:.4f} rad/s^2")
print(f"Waktu tali tegang     : {t_tegang:.4f} s")
print(f"Kecepatan sudut       : {omega_tegang:.4f} rad/s")
print(f"Energi kinetik rotasi : {energi_rotasi:.4f} J")
