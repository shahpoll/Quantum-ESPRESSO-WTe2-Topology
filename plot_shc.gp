set terminal pngcairo size 800,600 enhanced font 'Verdana,10'
set output 'z2_shc_spectrum.png'
set title "Spin Hall Conductivity - 1T'-WTe2"
set xlabel "Energy (eV)"
set ylabel "Conductivity (S/cm)"
set grid
plot "wte2-kubo_S_xy.dat" using 1:2 with lines lw 2 title "SHC (xy)"
