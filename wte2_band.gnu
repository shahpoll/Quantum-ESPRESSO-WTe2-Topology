set style data dots
set nokey
set xrange [0: 2.91902]
set yrange [-12.63348 :  2.41614]
set arrow from  0.89917, -12.63348 to  0.89917,   2.41614 nohead
set arrow from  1.39555, -12.63348 to  1.39555,   2.41614 nohead
set arrow from  2.42263, -12.63348 to  2.42263,   2.41614 nohead
set xtics ("G"  0.00000,"X"  0.89917,"M"  1.39555,"G"  2.42263,"Y"  2.91902)
 plot "wte2_band.dat"
