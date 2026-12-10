def estimar_costo_de_etiquetar(num_ejemplos, minutos_por_ejemplo, costo_por_hora):
    horas = (num_ejemplos * minutos_por_ejemplo) / 60
    costo = horas * costo_por_hora
    return horas, costo


# 1. ejemplo de la clase: 8 vs. 200 ejemplos (5 min/ej, $25/h)

print("=== 1. EJEMPLO DE LA CLASE (8 vs. 200 ejemplos) ===")
horas, costo = estimar_costo_de_etiquetar(8, 5, 25)
print(f"{horas:.2f} horas, aprox ${costo:.2f}")

horas2, costo2 = estimar_costo_de_etiquetar(200, 5, 25)
print(f"{horas2:.2f} horas, aprox ${costo2:.2f}")
print(f"factor de crecimiento en horas: {horas2 / horas:.1f}x, para 25x mas ejemplos")


# 2. mini-ejercicio: 500 ejemplos + 20% de segunda revisión

print("\n=== 2. MINI-EJERCICIO (500 ejemplos, 4 min/ej, $20/h) ===")
horas_base, costo_base = estimar_costo_de_etiquetar(500, 4, 20)
horas_rev, costo_rev = estimar_costo_de_etiquetar(500 * 0.20, 2, 20)

total_horas = horas_base + horas_rev
total_costo = costo_base + costo_rev
jornadas = total_horas / 8

print(f"etiquetado base: {horas_base:.2f} horas, aprox ${costo_base:.2f}")
print(f"segunda revision: {horas_rev:.2f} horas, aprox ${costo_rev:.2f}")
print(f"total: {total_horas:.2f} horas, aprox ${total_costo:.2f}")
print(f"jornadas de 8 horas: {jornadas:.1f}")


# 3. proyección para tu proyecto (clínica odontológica)
#    ajusta minutos_por_ejemplo, costo_por_hora y % revisión

print("\n=== 3. PROYECCION CLINICA ODONTOLOGICA ===")
MINUTOS_EJ = 4
TARIFA_HORA = 20
PCT_REVISION = 0.20
MINUTOS_REV = 2

for cantidad in (12, 200, 500):
    h_base, c_base = estimar_costo_de_etiquetar(cantidad, MINUTOS_EJ, TARIFA_HORA)
    h_rev, c_rev = estimar_costo_de_etiquetar(cantidad * PCT_REVISION, MINUTOS_REV, TARIFA_HORA)
    h_tot = h_base + h_rev
    c_tot = c_base + c_rev
    print(
        f"{cantidad:>3} ejemplos -> {h_tot:.2f} horas "
        f"({h_tot / 8:.1f} jornadas de 8h), aprox ${c_tot:.2f}"
    )
