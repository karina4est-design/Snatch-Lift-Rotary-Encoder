
import math
import csv
from pathlib import Path

# ==================================================
# 1. PARAMETER FISIKA
# ==================================================

m = 100.0
r = 0.2
tau_motor = 250.0
k = 50000.0
c = 200.0
g = 9.81

# Parameter komputasi
dt = 0.001
t_max = 5.0
jendela_transien = 0.5

# Membuat folder penyimpanan
folder_proyek = Path(__file__).resolve().parent
folder_data = folder_proyek / "data"
folder_grafik = folder_proyek / "grafik"

folder_data.mkdir(exist_ok=True)
folder_grafik.mkdir(exist_ok=True)


# ==================================================
# 2. SKENARIO SIMULASI
# ==================================================

# Format: nama, panjang tali kendur, momen inersia

skenario = [
    ("S1", 0.0, 5.0),
    ("S2", 0.1, 5.0),
    ("S3", 0.2, 5.0),
    ("I1", 0.1, 2.0),
    ("I3", 0.1, 8.0)
]


# ==================================================
# 3. FUNGSI TEGANGAN TALI
# ==================================================

def hitung_tegangan(keadaan, s0):

    theta, omega, y, v = keadaan

    x = r * theta - y - s0
    x_dot = r * omega - v

    if x < -1e-12:
        T = 0.0
    else:
        T = max(0.0, k * max(0.0, x) + c * x_dot)

    return T


# ==================================================
# 4. FUNGSI DINAMIKA SISTEM
# ==================================================

def hitung_percepatan(keadaan, s0, I, terangkat):

    T = hitung_tegangan(keadaan, s0)

    tau_tali = T * r

    # Hukum Newton rotasi
    alpha = (tau_motor - tau_tali) / I

    # Hukum Newton translasi
    if terangkat:
        a = (T - m * g) / m
    else:
        a = 0.0

    return T, tau_tali, alpha, a


# ==================================================
# 5. METODE NUMERIK EULER-CROMER
# ==================================================

def langkah_simulasi(keadaan, h, s0, I, terangkat):

    theta, omega, y, v = keadaan

    T, tau_tali, alpha, a = hitung_percepatan(
        keadaan, s0, I, terangkat
    )

    # Dinamika rotasi
    omega_baru = omega + alpha * h
    theta_baru = theta + omega_baru * h

    # Dinamika translasi
    if terangkat:
        v_baru = v + a * h
        y_baru = y + v_baru * h
    else:
        v_baru = 0.0
        y_baru = 0.0

    return (
        theta_baru,
        omega_baru,
        y_baru,
        v_baru
    )


# ==================================================
# 6. FUNGSI SIMULASI UTAMA
# ==================================================

def simulasi(s0, I, langkah_waktu):

    hasil = []

    # Kondisi awal
    t = 0.0
    alpha_awal = tau_motor / I

    # Waktu kelonggaran tali habis
    t_tegang = math.sqrt(
        2 * I * s0 / (r * tau_motor)
    )

    # Fungsi penyimpanan setiap langkah
    def simpan(t, keadaan, terangkat, fase):

        theta, omega, y, v = keadaan

        T, tau_tali, alpha, a = hitung_percepatan(
            keadaan, s0, I, terangkat
        )

        hasil.append([
            t, theta, omega, alpha,
            y, v, a, T, tau_tali, fase
        ])

    # ------------------------------------------------
    # FASE 1: TALI KENDUR
    # ------------------------------------------------

    while t < t_tegang - 1e-12:

        omega = alpha_awal * t
        theta = 0.5 * alpha_awal * t**2

        keadaan = (
            theta, omega, 0.0, 0.0
        )

        simpan(t, keadaan, False, "Kendur")

        t = min(t + langkah_waktu, t_tegang)

    # Kondisi tepat saat tali mulai tegang
    t = t_tegang

    keadaan = (
        s0 / r,
        alpha_awal * t_tegang,
        0.0,
        0.0
    )

    terangkat = hitung_tegangan(keadaan, s0) > m * g

    t_angkat = t if terangkat else None

    simpan(
        t, keadaan, terangkat,
        "Udara" if terangkat else "Lantai"
    )

    # ------------------------------------------------
    # FASE 2 DAN 3: TEGANG DAN TERANGKAT
    # ------------------------------------------------

    while t < t_max - 1e-12:

        h = min(langkah_waktu, t_max - t)

        keadaan_baru = langkah_simulasi(
            keadaan, h, s0, I, terangkat
        )

        T_baru = hitung_tegangan(keadaan_baru, s0)

        # Mendeteksi awal pengangkatan
        if not terangkat and T_baru > m * g:

            bawah = 0.0
            atas = h

            # Mencari waktu peralihan fase
            for _ in range(30):

                tengah = (bawah + atas) / 2

                percobaan = langkah_simulasi(
                    keadaan, tengah, s0, I, False
                )

                if hitung_tegangan(percobaan, s0) > m * g:
                    atas = tengah
                else:
                    bawah = tengah

            keadaan = langkah_simulasi(
                keadaan, atas, s0, I, False
            )

            t += atas

            terangkat = True
            t_angkat = t

            simpan(t, keadaan, True, "Udara")

            continue

        # Berhenti sebelum kontak ulang lantai
        if terangkat and keadaan_baru[2] < 0:
            break

        keadaan = keadaan_baru
        t += h

        fase = "Udara" if terangkat else "Lantai"

        simpan(t, keadaan, terangkat, fase)

    # ------------------------------------------------
    # EVALUASI HASIL SIMULASI
    # ------------------------------------------------

    if hasil[-1][0] < t_tegang + jendela_transien - 1e-9:
        raise RuntimeError(
            "Jendela transien tidak lengkap. "
            "Periksa kontak ulang lantai."
        )

    data_transien = [
        baris for baris in hasil
        if t_tegang - 1e-10 <= baris[0]
        <= t_tegang + jendela_transien + 1e-10
    ]

    omega_max = max(baris[2] for baris in data_transien)
    alpha_min = min(baris[3] for baris in data_transien)
    T_max = max(baris[7] for baris in data_transien)

    DAF = T_max / (m * g)

    return hasil, {
        "t_tegang": t_tegang,
        "t_angkat": t_angkat,
        "omega_tegang": alpha_awal * t_tegang,
        "omega_max": omega_max,
        "alpha_min": alpha_min,
        "T_max": T_max,
        "DAF": DAF
    }


# ==================================================
# 7. MENJALANKAN SEMUA VARIASI
# ==================================================

if __name__ == "__main__":
    rekap = []
    konvergensi = []

    print("=" * 58)
    print("SIMULASI DINAMIKA ROTASI DRUM HOIST CRANE")
    print("FENOMENA SNATCH LIFT")
    print("=" * 58)

    for nama, s0, I in skenario:

        hasil, evaluasi = simulasi(s0, I, dt)

        # Pemeriksaan kondisi fisika
        assert all(baris[4] >= 0 for baris in hasil)
        assert all(baris[7] >= 0 for baris in hasil)

        # Penyimpanan data setiap skenario
        nama_file = folder_data / f"{nama}.csv"

        with open(nama_file, "w", newline="") as file:

            writer = csv.writer(file)

            writer.writerow([
                "t", "theta", "omega", "alpha",
                "y", "v", "a", "T",
                "tau_tali", "fase"
            ])

            writer.writerows(hasil)

        # Menampilkan hasil
        print(f"\nSKENARIO {nama}")
        print(f"Panjang tali kendur : {s0} m")
        print(f"Momen inersia       : {I} kg.m^2")
        print(f"Waktu tali tegang   : {evaluasi['t_tegang']:.4f} s")

        if evaluasi["t_angkat"] is not None:
            print(f"Waktu terangkat     : {evaluasi['t_angkat']:.4f} s")
        else:
            print("Beban belum terangkat")

        print(f"Omega maksimum      : {evaluasi['omega_max']:.4f} rad/s")
        print(f"Alpha minimum       : {evaluasi['alpha_min']:.4f} rad/s^2")
        print(f"Tegangan maksimum   : {evaluasi['T_max']:.2f} N")
        print(f"DAF                 : {evaluasi['DAF']:.4f}")
        print("-" * 58)

        rekap.append([
            nama,
            s0,
            I,
            evaluasi["t_tegang"],
            evaluasi["t_angkat"],
            evaluasi["omega_tegang"],
            evaluasi["omega_max"],
            evaluasi["alpha_min"],
            evaluasi["T_max"],
            evaluasi["DAF"]
        ])

        # Uji konvergensi langkah waktu
        for h in [0.001, 0.0005, 0.00025]:

            _, uji = simulasi(s0, I, h)

            konvergensi.append([
                nama, h, uji["T_max"],
                uji["alpha_min"], uji["DAF"]
            ])


    # ==================================================
    # 8. MENYIMPAN REKAPITULASI
    # ==================================================

    with open(
        folder_data / "rekap.csv",
        "w", newline=""
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "Skenario",
            "Tali_kendur",
            "Inersia",
            "Waktu_tegang",
            "Waktu_angkat",
            "Omega_tegang",
            "Omega_max",
            "Alpha_min",
            "T_max",
            "DAF"
        ])

        writer.writerows(rekap)


    with open(
        folder_data / "konvergensi.csv",
        "w", newline=""
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "Skenario",
            "dt",
            "T_max",
            "Alpha_min",
            "DAF"
        ])

        writer.writerows(konvergensi)


    print("=" * 58)
    print("SELURUH SIMULASI SELESAI")
    print("Data tersimpan dalam folder data.")
    print("=" * 58)
