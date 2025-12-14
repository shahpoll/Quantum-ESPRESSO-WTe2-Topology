nk1 = 10
nk2 = 10
nk3 = 1

print("begin kpoints")
for i in range(nk1):
    for j in range(nk2):
        for k in range(nk3):
            # Wannier90 usually expects fractional coordinates 0..1
            kx = i / nk1
            ky = j / nk2
            kz = k / nk3 # usually 0 if nk3=1
            print(f"{kx:.6f} {ky:.6f} {kz:.6f}")
print("end kpoints")
