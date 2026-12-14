
import csv
import math
from pathlib import Path
from bisect import bisect_left

# 1. PARAMETER ROTARY ENCODER

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"

PPR = 1024
QUADRATURE = 4
CPR = PPR * QUADRATURE

FS = 100
TS = 1 / FS

Q = 2 * math.pi / CPR

print("Resolusi encoder:", CPR, "count/putaran")
print("Resolusi sudut:", Q, "rad/count")
print("Interval sampling:", TS, "s")


# 2. MEMBACA DATA MEKANIS S2

with open(DATA / "S2.csv", newline="") as file:
    reader = csv.DictReader(file)

    data = [
        {
            "t": float(row["t"]),
            "theta": float(row["theta"]),
            "omega": float(row["omega"]),
            "alpha": float(row["alpha"])
        }
        for row in reader
    ]

times = [row["t"] for row in data]

print("Jumlah data mekanis:", len(data))


# 3. FUNGSI INTERPOLASI

def interpolasi(t, kolom):
    i = bisect_left(times, t)

    if i == 0:
        return data[0][kolom]

    if i >= len(data):
        return data[-1][kolom]

    t1 = data[i - 1]["t"]
    t2 = data[i]["t"]

    y1 = data[i - 1][kolom]
    y2 = data[i][kolom]

    return y1 + (y2 - y1) * (t - t1) / (t2 - t1)


# 4. SIMULASI ROTARY ENCODER

hasil = []

theta_lama = None
omega_lama = None

jumlah_sampel = int(times[-1] / TS + 1e-9)

for j in range(jumlah_sampel + 1):

    t = j * TS

    theta_asli = interpolasi(t, "theta")
    omega_asli = interpolasi(t, "omega")
    alpha_asli = interpolasi(t, "alpha")

    count = round(theta_asli / Q)

    theta_encoder = count * Q

    if theta_lama is None:
        omega_encoder = math.nan
    else:
        omega_encoder = (
            theta_encoder - theta_lama
        ) / TS

    if omega_lama is None or math.isnan(omega_lama):
        alpha_encoder = math.nan
    else:
        alpha_encoder = (
            omega_encoder - omega_lama
        ) / TS

    error_theta = theta_encoder - theta_asli
    error_omega = omega_encoder - omega_asli
    error_alpha = alpha_encoder - alpha_asli

    hasil.append([
        t,
        theta_asli,
        theta_encoder,
        omega_asli,
        omega_encoder,
        alpha_asli,
        alpha_encoder,
        count,
        error_theta,
        error_omega,
        error_alpha
    ])

    theta_lama = theta_encoder
    omega_lama = omega_encoder


# 5. MENYIMPAN HASIL ENCODER

with open(
    DATA / "encoder_S2.csv",
    "w",
    newline=""
) as file:

    writer = csv.writer(file)

    writer.writerow([
        "t",
        "theta_model",
        "theta_encoder",
        "omega_model",
        "omega_encoder",
        "alpha_model",
        "alpha_encoder",
        "count",
        "error_theta",
        "error_omega",
        "error_alpha"
    ])

    writer.writerows(hasil)

print("Simulasi encoder selesai.")


# 6. MENENTUKAN JENDELA PENGAMATAN

# Parameter baseline S2
I = 5.0
s0 = 0.1
r = 0.2
tau = 250.0

# Menghitung waktu tali mulai tegang
tc = math.sqrt((2 * I * s0) / (r * tau))

awal = tc
akhir = tc + 0.5

jendela = [
    row for row in hasil
    if awal <= row[0] <= akhir
]

print("Waktu tali tegang:", tc, "s")
print("Jumlah sampel dalam jendela:", len(jendela))

# 7. FUNGSI PERHITUNGAN GALAT

def hitung_galat(errors):

    valid = [
        e for e in errors
        if math.isfinite(e)
    ]

    n = len(valid)

    if n == 0:
        raise ValueError("Tidak ada data galat valid.")

    mae = sum(abs(e) for e in valid) / n

    rmse = math.sqrt(
        sum(e**2 for e in valid) / n
    )

    bias = sum(valid) / n

    return mae, rmse, bias


# 8. MENGHITUNG DAN MENYIMPAN GALAT

ringkasan = [
    ("Posisi sudut", "rad", 8),
    ("Kecepatan sudut", "rad/s", 9),
    ("Percepatan sudut", "rad/s^2", 10)
]

with open(
    DATA / "galat_encoder.csv",
    "w",
    newline=""
) as file:

    writer = csv.writer(file)

    writer.writerow([
        "Besaran",
        "Satuan",
        "MAE",
        "RMSE",
        "Bias"
    ])

    for nama, satuan, indeks in ringkasan:

        errors = [
            row[indeks] for row in jendela
        ]

        mae, rmse, bias = hitung_galat(errors)

        writer.writerow([
            nama,
            satuan,
            mae,
            rmse,
            bias
        ])

        print()
        print(nama)
        print("MAE =", mae)
        print("RMSE =", rmse)
        print("Bias =", bias)


print()
print("SELURUH SIMULASI ENCODER SELESAI")
print("Hasil tersimpan di folder data.")
