
# ==================================================
# VISUALISASI DINAMIKA ROTASI SNATCH LIFT
# ==================================================

reset

# Format penyimpanan gambar
set terminal pngcairo size 1600,1000 enhanced font "Arial,16"

# Format pembacaan CSV
set datafile separator ","

# Pengaturan tampilan grafik
set grid
set key top right
set border linewidth 1.5
set xlabel "Waktu (s)"

# Fokus pada respons transien awal
set xrange [0:1]

# Pengaturan warna dan garis
set style line 1 lc rgb "#0072B2" lw 3
set style line 2 lc rgb "#D55E00" lw 3 dt 2
set style line 3 lc rgb "#009E73" lw 3 dt 3


# ==================================================
# GRAFIK 1
# KECEPATAN SUDUT - VARIASI TALI KENDUR
# ==================================================

set output "grafik/01_omega_kendur.png"

set title "Pengaruh Panjang Tali Kendur terhadap Kecepatan Sudut"

set ylabel "Kecepatan Sudut (rad/s)"

plot "data/S1.csv" using 1:3 with lines ls 1 title "s0 = 0 m", \
     "data/S2.csv" using 1:3 with lines ls 2 title "s0 = 0.1 m", \
     "data/S3.csv" using 1:3 with lines ls 3 title "s0 = 0.2 m"


# ==================================================
# GRAFIK 2
# PERCEPATAN SUDUT - VARIASI TALI KENDUR
# ==================================================

set output "grafik/02_alpha_kendur.png"

set title "Pengaruh Panjang Tali Kendur terhadap Percepatan Sudut"

set ylabel "Percepatan Sudut (rad/s^2)"

plot "data/S1.csv" using 1:4 with lines ls 1 title "s0 = 0 m", \
     "data/S2.csv" using 1:4 with lines ls 2 title "s0 = 0.1 m", \
     "data/S3.csv" using 1:4 with lines ls 3 title "s0 = 0.2 m"


# ==================================================
# GRAFIK 3
# TEGANGAN TALI - VARIASI TALI KENDUR
# ==================================================

set output "grafik/03_tegangan_kendur.png"

set title "Pengaruh Panjang Tali Kendur terhadap Tegangan Tali"

set ylabel "Tegangan Tali (N)"

plot "data/S1.csv" using 1:8 with lines ls 1 title "s0 = 0 m", \
     "data/S2.csv" using 1:8 with lines ls 2 title "s0 = 0.1 m", \
     "data/S3.csv" using 1:8 with lines ls 3 title "s0 = 0.2 m"


# ==================================================
# GRAFIK 4
# KECEPATAN SUDUT - VARIASI MOMEN INERSIA
# ==================================================

set output "grafik/04_omega_inersia.png"

set title "Pengaruh Momen Inersia terhadap Kecepatan Sudut"

set ylabel "Kecepatan Sudut (rad/s)"

plot "data/I1.csv" using 1:3 with lines ls 1 title "I = 2 kg m^2", \
     "data/S2.csv" using 1:3 with lines ls 2 title "I = 5 kg m^2", \
     "data/I3.csv" using 1:3 with lines ls 3 title "I = 8 kg m^2"


# ==================================================
# GRAFIK 5
# PERCEPATAN SUDUT - VARIASI MOMEN INERSIA
# ==================================================

set output "grafik/05_alpha_inersia.png"

set title "Pengaruh Momen Inersia terhadap Percepatan Sudut"

set ylabel "Percepatan Sudut (rad/s^2)"

plot "data/I1.csv" using 1:4 with lines ls 1 title "I = 2 kg m^2", \
     "data/S2.csv" using 1:4 with lines ls 2 title "I = 5 kg m^2", \
     "data/I3.csv" using 1:4 with lines ls 3 title "I = 8 kg m^2"


# ==================================================
# GRAFIK 6
# TEGANGAN TALI - VARIASI MOMEN INERSIA
# ==================================================

set output "grafik/06_tegangan_inersia.png"

set title "Pengaruh Momen Inersia terhadap Tegangan Tali"

set ylabel "Tegangan Tali (N)"

plot "data/I1.csv" using 1:8 with lines ls 1 title "I = 2 kg m^2", \
     "data/S2.csv" using 1:8 with lines ls 2 title "I = 5 kg m^2", \
     "data/I3.csv" using 1:8 with lines ls 3 title "I = 8 kg m^2"


# ==================================================
# MENUTUP FILE OUTPUT
# ==================================================

unset output

print "Seluruh grafik berhasil dibuat."
