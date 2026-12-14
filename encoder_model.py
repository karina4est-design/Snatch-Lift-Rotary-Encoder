
import math
from bisect import bisect_left


def simulasi_encoder(hasil, t_tegang, ppr=1024, fs=100):

    # ======================================
    # 1. PARAMETER ENCODER
    # ======================================

    quadrature = 4
    cpr = ppr * quadrature

    q = 2 * math.pi / cpr

    ts = 1 / fs

    times = [row[0] for row in hasil]


    # ======================================
    # 2. INTERPOLASI DATA MODEL
    # ======================================

    def interpolasi(t, kolom):

        i = bisect_left(times, t)

        if i == 0:
            return hasil[0][kolom]

        if i >= len(hasil):
            return hasil[-1][kolom]

        t1 = times[i - 1]
        t2 = times[i]

        y1 = hasil[i - 1][kolom]
        y2 = hasil[i][kolom]

        return y1 + (y2 - y1) * (t - t1) / (t2 - t1)


    # ======================================
    # 3. SIMULASI PENGUKURAN
    # ======================================

    data_encoder = []

    theta_lama = None
    omega_lama = None

    jumlah_sampel = int(times[-1] / ts + 1e-9)

    for j in range(jumlah_sampel + 1):

        t = j * ts

        theta_model = interpolasi(t, 1)
        omega_model = interpolasi(t, 2)
        alpha_model = interpolasi(t, 3)

        count = round(theta_model / q)

        theta_encoder = count * q

        if theta_lama is None:

            omega_encoder = math.nan

        else:

            omega_encoder = (
                theta_encoder - theta_lama
            ) / ts


        if omega_lama is None or math.isnan(omega_lama):

            alpha_encoder = math.nan

        else:

            alpha_encoder = (
                omega_encoder - omega_lama
            ) / ts


        error_theta = theta_encoder - theta_model
        error_omega = omega_encoder - omega_model
        error_alpha = alpha_encoder - alpha_model


        data_encoder.append([
            t,
            theta_model,
            theta_encoder,
            omega_model,
            omega_encoder,
            alpha_model,
            alpha_encoder,
            count,
            error_theta,
            error_omega,
            error_alpha
        ])

        theta_lama = theta_encoder
        omega_lama = omega_encoder


    # ======================================
    # 4. JENDELA EVALUASI TRANSIEN
    # ======================================

    jendela = [
        row for row in data_encoder
        if t_tegang <= row[0] <= t_tegang + 0.5
    ]


    # ======================================
    # 5. PERHITUNGAN GALAT
    # ======================================

    def hitung_galat(indeks):

        error = [
            row[indeks]
            for row in jendela
            if math.isfinite(row[indeks])
        ]

        n = len(error)

        if n == 0:

            return math.nan, math.nan, math.nan

        mae = sum(abs(e) for e in error) / n

        rmse = math.sqrt(
            sum(e**2 for e in error) / n
        )

        bias = sum(error) / n

        return mae, rmse, bias


    ringkasan = []

    for nama, satuan, indeks in [
        ("Posisi sudut", "rad", 8),
        ("Kecepatan sudut", "rad/s", 9),
        ("Percepatan sudut", "rad/s²", 10)
    ]:

        mae, rmse, bias = hitung_galat(indeks)

        ringkasan.append([
            nama,
            satuan,
            mae,
            rmse,
            bias
        ])

    return data_encoder, ringkasan
