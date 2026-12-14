
# Pemodelan dan Simulasi Dinamika Rotasi Drum Hoist Crane pada Fenomena Snatch Lift dengan Pendekatan Pengukuran Rotary Encoder

## Deskripsi Proyek

Proyek ini membahas dinamika rotasi drum hoist crane
ketika mengangkat beban dengan kondisi awal tali kendur
(snatch lift).

Ketika tali yang sebelumnya kendur menjadi tegang,
terjadi perubahan tegangan tali dan respons gerak
rotasi drum secara transien.

Rotary encoder dimodelkan sebagai instrumen virtual
untuk mengukur posisi sudut serta mengestimasi
kecepatan dan percepatan sudut drum.

## Rumusan Masalah

1. Bagaimana pengaruh kelonggaran awal tali dan momen
   inersia terhadap respons dinamika rotasi drum hoist
   crane pada fenomena snatch lift?

2. Bagaimana karakteristik hasil pengukuran rotary
   encoder virtual dalam mengestimasi posisi sudut,
   kecepatan sudut, dan percepatan sudut drum?

## Tujuan

- Mengetahui pengaruh kelonggaran tali terhadap
  respons dinamika rotasi drum.
- Mengetahui pengaruh momen inersia terhadap
  respons dinamika rotasi drum.
- Mengevaluasi hasil pengukuran rotary encoder virtual.

## Metode Simulasi

- Pemodelan berdasarkan hukum Newton translasi
  dan rotasi.
- Pemodelan tali menggunakan sistem pegas dan redaman.
- Penyelesaian numerik menggunakan Euler-Cromer.
- Pemodelan rotary encoder incremental.
- Uji konvergensi terhadap langkah waktu.
- Verifikasi numerik menggunakan MATLAB ode45.

## Parameter Simulasi

| Parameter | Nilai | Satuan |
|---|---:|---|
| Massa beban | 100 | kg |
| Jari-jari drum | 0.2 | m |
| Torsi penggerak | 250 | N.m |
| Kekakuan tali | 50000 | N/m |
| Koefisien redaman | 200 | N.s/m |
| Gravitasi | 9.81 | m/s² |
| Langkah waktu utama | 0.001 | s |
| Durasi simulasi | 1 | s |
| Resolusi encoder | 1024 | PPR |

Parameter merupakan nilai nominal untuk pemodelan
dan studi numerik, bukan hasil pengukuran langsung
pada hoist crane tertentu.

## Skenario Simulasi

| Skenario | Kelonggaran tali (m) | Inersia (kg.m²) |
|---|---:|---:|
| S1 | 0 | 5 |
| S2 | 0.1 | 5 |
| S3 | 0.2 | 5 |
| I1 | 0.1 | 2 |
| I3 | 0.1 | 8 |

Skenario S2 digunakan sebagai kondisi acuan.

## Perangkat Lunak

- Python
- Visual Studio Code
- Gnuplot
- Microsoft Excel
- MATLAB
- Git dan GitHub

## Struktur File

- simulasi.py : simulasi dinamika rotasi.
- encoder.py : simulasi rotary encoder virtual.
- grafik.gp : visualisasi dinamika rotasi.
- grafik encoder.gp : visualisasi hasil encoder.
- uji awal.py : pengujian awal model.
- validasi_matlab.m : verifikasi numerik.
- data/ : data hasil simulasi.
- grafik/ : grafik hasil simulasi.

## Cara Menjalankan Simulasi

Jalankan program Python melalui terminal:

```bash
python simulasi.py
python encoder.py
```

Jalankan visualisasi melalui Gnuplot:

```gnuplot
load "grafik.gp"
load "grafik encoder.gp"
```

Jalankan verifikasi melalui MATLAB:

```matlab
validasi_matlab
```

## Verifikasi Numerik

Uji konvergensi dilakukan menggunakan tiga langkah
waktu, yaitu 0.001 s, 0.0005 s, dan 0.00025 s.

Hasil Python dibandingkan dengan MATLAB ode45
untuk mengevaluasi konsistensi numerik.

Selisih maksimum pada uji konvergensi adalah 0.3715%,
sedangkan selisih relatif maksimum terhadap MATLAB
ode45 pada parameter yang dibandingkan adalah 0.4994%.

## Batasan Proyek

Proyek ini merupakan simulasi numerik dan pemodelan
instrumen virtual, bukan pengujian eksperimental
pada hoist crane sebenarnya.

## Status Pengembangan

- [x] Pemodelan matematis
- [x] Simulasi dinamika rotasi
- [x] Simulasi rotary encoder
- [x] Visualisasi Gnuplot
- [x] Uji konvergensi
- [x] Verifikasi MATLAB
- [x] Integrasi GitHub
- [ ] Pengembangan GUI
- [ ] Pembahasan hasil
- [ ] Laporan akhir
