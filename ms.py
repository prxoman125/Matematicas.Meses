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
    "Escribe tu formula usando solo letras minusculas como variables. Puedes"
    " escribir multiplicaciones como 2x o 3b sin usar el signo de multiplicar."
)

# Ejemplos prácticos en la interfaz
with st.expander("Ver ejemplos practicos"):
  st.markdown("""
    - **Precio con descuento:** `p - (p * d / 100)` (donde `p` es precio y `d` es porcentaje de descuento)
    - **Area de un rectangulo:** `b * h` (donde `b` es base y `h` es altura)
    - **Distancia recorrida:** `v * t` (donde `v` es velocidad y `t` es tiempo)
    - **Perimetro de un rectangulo:** `2b + 2h`
    - **Costo total con IVA (16%):** `1.16p`
    """)

# Inicializar estado para exponentes por variable
if "exponentes" not in st.session_state:
  st.session_state.exponentes = {}

formula_texto = st.text_input(
    "Escribe tu formula aqui (solo minusculas):",
    value="2x + 3b",
    help=(
        "Usa solo letras minusculas. Puedes usar +, -, *, / y ** o ^ para"
        " potencias. Tambien puedes juntar numeros y letras como 2x o 3b."
    ),
)

# Transformaciones para permitir 2x, 3b y ^ como potencia
transformaciones = standard_transformations + (
    implicit_multiplication_application,
    convert_xor,
)

if formula_texto:
  # Validación para permitir únicamente minúsculas
  if any(c.isupper() for c in formula_texto):
    st.warning("Solo se permiten letras minusculas en la formula.")
  else:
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

        col_b1, col_b2, col_b3, col_b4 = st.columns(4)
        with col_b1:
          if st.button("Sin exponente (1)"):
            st.session_state.exponentes[var_seleccionada] = 1
        with col_b2:
          if st.button("Exponente ^2"):
            st.session_state.exponentes[var_seleccionada] = 2
        with col_b3:
          if st.button("Exponente ^3"):
            st.session_state.exponentes[var_seleccionada] = 3
        with col_b4:
          if st.button("Exponente ^4"):
            st.session_state.exponentes[var_seleccionada] = 4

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
