"""Model eksplorasi: persamaan asli Euler-Cromer, dengan parameter lokal.
Model penelitian asli tetap berada di simulasi.py.
"""
import math

def simulasi_fleksibel(s0, I, langkah_waktu, m, r, tau_motor, k, c, g, t_max):
    jendela_transien = 0.5
    values = (s0, I, langkah_waktu, m, r, tau_motor, k, c, g, t_max)
    if not all(math.isfinite(x) for x in values):
        raise ValueError("Semua parameter harus berupa angka terbatas.")
    if min(I, langkah_waktu, m, r, tau_motor, k, g, t_max) <= 0 or min(s0,c) < 0:
        raise ValueError("Massa, radius, inersia, torsi, kekakuan, gravitasi, dt, durasi harus positif; kelonggaran dan redaman tidak boleh negatif.")
    if t_max / langkah_waktu > 200000:
        raise ValueError("Maksimum 200.000 langkah per simulasi agar antarmuka tidak macet. Perbesar dt atau kurangi durasi.")
    if math.sqrt(2*I*s0/(r*tau_motor)) + jendela_transien > t_max + 1e-10:
        raise ValueError("Durasi terlalu pendek untuk mengamati kelonggaran habis dan jendela transien 0,5 s.")
    inverse_mass = r*r/I + 1/m
    if langkah_waktu * math.sqrt(k*inverse_mass) > 0.2 or langkah_waktu * c*inverse_mass > 0.2:
        raise ValueError("dt terlalu besar untuk parameter ini. Perkecil dt. Ini skrining konservatif, bukan bukti konvergensi.")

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

        if not all(math.isfinite(x) for x in (t, theta, omega, alpha, y, v, a, T, tau_tali)):
            raise RuntimeError("Hasil tidak hingga. Periksa parameter dan perkecil dt.")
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
