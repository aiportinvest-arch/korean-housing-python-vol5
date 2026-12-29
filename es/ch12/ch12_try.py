# Capítulo 12, pruébelo usted mismo: aritmética de estrés del depósito
# (números inventados), montos por caso de la tabla 12-1 y una prueba
# sintética de desfase. Solo biblioteca estándar. No estima ninguna
# probabilidad: solo cuenta cuánto duele si ocurre.
# Dinero: en los comentarios, unidades de 100 millones de wones.

# (1) libro original 12.2: el depósito es la parte s del patrimonio y
#     la parte d vuelve un año tarde: queda atado s*d del patrimonio
print("(1) depósito 60% del patrimonio, 20% un año tarde:",
      f"atado {0.60 * 0.20:.0%}")
for s in (0.30, 0.60, 0.90):
    row = " / ".join(f"{s * d:.0%}" for d in (0.10, 0.20, 0.50))
    print(f"    depósito {s:.0%}: tarde 10%/20%/50% -> {row}")

# (2) Tabla 12-1, escrita a mano. Unidad: 100 millones de wones. No hay
#     denominador (volumen asegurado): no es una tasa de accidentes
T121 = {2023: (43347, 19350, 35544, None),
        2024: (44896, 20941, 39948, 18553),
        2025: (12446, 6677, 17935, 9124)}
print("(2) Tabla 12-1: promedio por caso (100 millones de wones)")
for y, (acc, n_acc, sub, n_sub) in T121.items():
    per = f"{sub / n_sub:.2f}" if n_sub else "cuenta no confirmada"
    print(f"    {y}: accidentes {acc:,} / {n_acc:,} = "
          f"{acc / n_acc:.2f} por caso")
    print(f"          pagado por dueños {sub:,}, por caso {per}")
print("    pagado / accidentes del mismo año:",
      ", ".join(f"{y} {v[2] / v[0]:.2f}" for y, v in T121.items()))

# (3) por qué no dividir los dos números de un año: prueba sintética.
# Suponga que el pago llega de 0 a 2 años después (inventado).
LAG = (0.35, 0.45, 0.20)      # mismo año, siguiente, el otro
acc_path = {2020: 5000, 2021: 6000, 2022: 12000, 2023: 43000,
            2024: 45000, 2025: 12000}     # montos inventados
sub_path = {y: 0.0 for y in acc_path}
for y, a in acc_path.items():
    for k, w in enumerate(LAG):
        if y + k in sub_path:
            sub_path[y + k] += a * w * 0.85   # se paga 85% (supuesto)
print("(3) sintético: se paga el 85% todos los años")
for y in acc_path:
    print(f"    {y}: accidentes {acc_path[y]:>6,} pagado "
          f"{sub_path[y]:>9,.0f}  razón del año "
          f"{sub_path[y] / acc_path[y]:.2f}")
print("    -> la parte real siempre es 0.85, pero si los accidentes")
print("       caen, la razón del año pasa de 1 (como en 2025)")

# (4) inquilino con depósito grande que además tiene REIT (inventado)
nw, dep, fin = 5.0, 3.0, 2.0   # x 100 millones: patrimonio 5
for reit in (0.0, 0.2, 0.5):   # parte en REIT de lo financiero
    for shock in (0.0, -0.20):             # choque de precios
        late = 0.20 if shock < 0 else 0.0  # 20% del depósito tarde
        reit_ret = 1.2 * shock             # REIT se mueve 1.2x
        fin_after = (fin * (1 - reit)
                     + fin * reit * (1 + reit_ret))
        usable = dep * (1 - late) + fin_after
        print(f"(4) REIT {reit:.0%}, precios {shock:+.0%}: "
              f"utilizable en un año {usable:.2f} "
              f"({usable / nw:.0%} del patrimonio)")

# (5) misma parte tarde, más espera: costo de oportunidad (inventado)
for months in (0, 3, 6, 12):
    cost = dep * 0.20 * 0.035 * months / 12    # 3.5% al año
    print(f"(5) 20% del depósito {months:>2} meses tarde: cuesta "
          f"unos KRW {cost * 1e8:,.0f}")
