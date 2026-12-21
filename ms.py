import ast
import operator
import sympy as sp
import streamlit as st

st.set_page_config(page_title="Creador de Fórmulas", page_icon="🧮")

st.title("🧮 Creador de Fórmulas Matemáticas")
st.write("Escribe cualquier fórmula usando letras o palabras como variables y asígnales el valor que quieras.")

# Guardar historial en la sesión
if "historial" not in st.session_state:
    st.session_state.historial = []

# Entrada de la fórmula
formula_input = st.text_input(
    "Escribe tu fórmula:",
    value="(a + b) * c / 2",
    help="Puedes usar +, -, *, /, ** (potencias), y funciones como sqrt(), sin(), cos(), log(), etc."
)

if formula_input.strip():
    try:
        # Convertimos el texto a una expresión matemática de SymPy
        expr = sp.sympify(formula_input)
        
        # Extraemos todas las variables ordenadas alfabéticamente
        variables = sorted(expr.free_symbols, key=lambda s: s.name)
        
        st.divider()
        st.subheader("1. Asigna valores a tus variables")
        
        valores = {}
        if variables:
            # Creamos columnas para que se vea ordenado
            cols = st.columns(min(len(variables), 3))
            for i, var in enumerate(variables):
                with cols[i % 3]:
                    valores[var] = st.number_input(
                        f"Valor de **{var.name}**:",
                        value=1.0,
                        step=1.0,
                        format="%.4f",
                        key=f"var_{var.name}"
                    )
        else:
            st.info("Tu fórmula no tiene variables (es una operación numérica directa).")

        # Calcular resultado sustituyendo las variables
        resultado_expr = expr.subs(valores)
        resultado_num = resultado_expr.evalf()

        st.divider()
        st.subheader("2. Resultado")
        
        # Mostrar la fórmula en formato matemático bonito
        st.latex(sp.latex(expr))
        
        # Mostrar resultado numérico
        try:
            valor_final = float(resultado_num)
            st.success(f"**Resultado:** {valor_final:g}")
        except TypeError:
            # Por si el resultado es un número complejo o simbólico
            st.success(f"**Resultado:** {resultado_num}")

        # Botón para guardar en el historial
        if st.button("Guardar en el historial"):
            vars_str = ", ".join([f"{k.name}={v:g}" for k, v in valores.items()])
            st.session_state.historial.insert(0, {
                "formula": formula_input,
                "valores": vars_str if vars_str else "Sin variables",
                "resultado": str(round(float(resultado_num), 4)) if resultado_num.is_real else str(resultado_num)
            })

    except Exception as e:
        st.error(f"No se pudo entender la fórmula. Revisa que esté bien escrita.\n\n**Detalle:** {e}")

# Mostrar historial
if st.session_state.historial:
    st.divider()
    st.subheader("📜 Historial de cálculos")
    st.table(st.session_state.historial)
    if st.button("Limpiar historial"):
        st.session_state.historial = []
        st.rerun()
