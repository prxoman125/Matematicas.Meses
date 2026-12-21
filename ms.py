import streamlit as st
import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

st.set_page_config(page_title="Creador de Formulas")

st.title("Creador de Formulas Matematicas")
st.write(
    "Escribe tu formula usando letras como variables. Puedes escribir cosas como"
    " 2X o 3B sin necesidad de poner el signo de multiplicar."
)

# Inicializar estado para exponentes por variable
if "exponentes" not in st.session_state:
  st.session_state.exponentes = {}

formula_texto = st.text_input(
    "Escribe tu formula aqui:",
    value="2X + 3B",
    help=(
        "Puedes usar + para sumar, - para restar, * o espacios/juntar letras"
        " para multiplicar (ej. 2X), / para dividir y ** o ^ para potencias."
    ),
)

# Transformaciones para permitir 2X, 3B y ^ como potencia
transformaciones = standard_transformations + (
    implicit_multiplication_application,
    convert_xor,
)

if formula_texto:
  try:
    expresion_base = parse_expr(
        formula_texto, transformations=transformaciones
    )

    variables = sorted(
        list(expresion_base.free_symbols), key=lambda s: s.name
    )

    # Limpiar exponentes de variables que ya no están en la fórmula
    nombres_actuales = {v.name for v in variables}
    st.session_state.exponentes = {
        k: v
        for k, v in st.session_state.exponentes.items()
        if k in nombres_actuales
    }

    if variables:
      st.subheader("Exponentes por variable")
      st.write(
          "Elige una variable y usa los botones para cambiar su exponente:"
      )

      var_seleccionada = st.selectbox(
          "Selecciona una variable:",
          options=[v.name for v in variables],
      )

      exp_actual = st.session_state.exponentes.get(var_seleccionada, 1)

      col_b1, col_b2, col_b3, col_b4 = st.columns(4)
      with col_b1:
        if st.button("Sin exponente (1)"):
          st.session_state.exponentes[var_seleccionada] = 1
          exp_actual = 1
      with col_b2:
        if st.button("Exponente ^2"):
          st.session_state.exponentes[var_seleccionada] = 2
          exp_actual = 2
      with col_b3:
        if st.button("Exponente ^3"):
          st.session_state.exponentes[var_seleccionada] = 3
          exp_actual = 3
      with col_b4:
        if st.button("Exponente ^4"):
          st.session_state.exponentes[var_seleccionada] = 4
          exp_actual = 4

      st.write(
          f"Variable seleccionada: **{var_seleccionada}** | Exponente actual:"
          f" **{st.session_state.exponentes.get(var_seleccionada, 1)}**"
      )

      # Aplicar exponentes seleccionados a cada variable dentro de la expresión
      sustitucion_potencias = {}
      for v in variables:
        pot = st.session_state.exponentes.get(v.name, 1)
        if pot != 1:
          sustitucion_potencias[v] = v**pot

      expresion_final = expresion_base.subs(sustitucion_potencias)

      st.subheader("Formula resultante")
      st.latex(sp.latex(expresion_final))

      st.subheader("Valores de las variables (paso de 0.1)")
      valores = {}
      columnas = st.columns(min(len(variables), 3))

      for i, var in enumerate(variables):
        with columnas[i % 3]:
          valores[var] = st.number_input(
              f"Valor para {var}:",
              value=1.0,
              step=0.1,
              format="%.1f",
              key=f"num_{var}",
          )

      resultado = expresion_final.subs(valores).evalf()
      st.subheader("Resultado")
      st.success(f"{float(resultado):.4f}")

    else:
      st.subheader("Formula")
      st.latex(sp.latex(expresion_base))
      resultado = expresion_base.evalf()
      st.subheader("Resultado")
      st.success(f"{float(resultado):.4f}")

  except Exception:
    st.error(
        "No se pudo interpretar la formula. Revisa la sintaxis (por ejemplo,"
        " usa parentesis cuando lo necesites)."
    )
