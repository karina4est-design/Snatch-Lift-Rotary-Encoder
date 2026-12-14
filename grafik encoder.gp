reset

set datafile separator ","
set datafile missing "nan"

set grid
set xlabel "Waktu (s)"
set xrange [0:0.7]
set key top right

set style line 1 lc rgb "#0072B2" lw 3
set style line 2 lc rgb "#D55E00" lw 2 pt 7 ps 0.6

# ==========================================
# MENYIMPAN SELURUH GRAFIK KE FILE PNG
# ==========================================

set terminal pngcairo size 1400,850 enhanced font "Arial,16"

# GRAFIK 7 - POSISI SUDUT

set output "grafik/07_theta_encoder.png"
set title "Perbandingan Posisi Sudut"
set ylabel "Posisi sudut (rad)"

plot "data/S2.csv" using 1:2 with lines ls 1 title "Model fisika", \
     "data/encoder_S2.csv" using 1:3 with points ls 2 title "Rotary encoder"

# GRAFIK 8 - KECEPATAN SUDUT

set output "grafik/08_omega_encoder.png"
set title "Perbandingan Kecepatan Sudut"
set ylabel "Kecepatan sudut (rad/s)"

plot "data/S2.csv" using 1:3 with lines ls 1 title "Model fisika", \
     "data/encoder_S2.csv" using 1:5 with linespoints ls 2 title "Rotary encoder"

# GRAFIK 9 - PERCEPATAN SUDUT

set output "grafik/09_alpha_encoder.png"
set title "Perbandingan Percepatan Sudut"
set ylabel "Percepatan sudut (rad/s^2)"

plot "data/S2.csv" using 1:4 with lines ls 1 title "Model fisika", \
     "data/encoder_S2.csv" using 1:7 with linespoints ls 2 title "Rotary encoder"

unset output

# ==========================================
# MENAMPILKAN SEMUA GRAFIK DI GNUPLOT
# ==========================================

set terminal windows size 1100,900 enhanced font "Arial,10"

set multiplot layout 3,1 title "Simulasi Rotary Encoder - S2"

set title "Posisi Sudut"
set ylabel "Sudut (rad)"

plot "data/S2.csv" using 1:2 with lines ls 1 title "Model fisika", \
     "data/encoder_S2.csv" using 1:3 with points ls 2 title "Rotary encoder"

set title "Kecepatan Sudut"
set ylabel "Omega (rad/s)"

plot "data/S2.csv" using 1:3 with lines ls 1 title "Model fisika", \
     "data/encoder_S2.csv" using 1:5 with linespoints ls 2 title "Rotary encoder"

set title "Percepatan Sudut"
set ylabel "Alpha (rad/s^2)"

plot "data/S2.csv" using 1:4 with lines ls 1 title "Model fisika", \
     "data/encoder_S2.csv" using 1:7 with linespoints ls 2 title "Rotary encoder"

unset multiplot

print "Seluruh grafik berhasil disimpan."



