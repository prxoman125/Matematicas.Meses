import sympy as sp
import streamlit as st

st.set_page_config(page_title="Creador de Fórmulas", page_icon="🧮")

# Reduce el espacio vertical entre secciones
st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 1.5rem;
        }
        hr.compact-divider {
            margin: 0.5rem 0;
            border: none;
            border-top: 1px solid rgba(128, 128, 128, 0.25);
        }
        div[data-testid="stVerticalBlock"] {
            gap: 0.45rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🧮 Creador de Fórmulas Matemáticas")
st.write("Escribe cualquier fórmula usando letras o palabras como variables y asígnales el valor que quieras.")

formula_input = st.text_input(
    "Escribe tu fórmula:",
    value="(a + b) * c / 2",
    help="Puedes usar +, -, *, /, ** (potencias), y funciones como sqrt(), sin(), cos(), log(), etc.",
)

if formula_input.strip():
    try:
        expr = sp.sympify(formula_input)
        variables = sorted(expr.free_symbols, key=lambda s: s.name)

        st.markdown('<hr class="compact-divider">', unsafe_allow_html=True)
        st.subheader("1. Asigna valores a tus variables")

        valores = {}
        if variables:
            cols = st.columns(min(len(variables), 3))
            for i, var in enumerate(variables):
                with cols[i % 3]:
                    valores[var] = st.number_input(
                        f"Valor de **{var.name}**:",
                        value=1.0,
                        step=1.0,
                        format="%.4f",
                        key=f"var_{var.name}",
                    )
        else:
            st.info("Tu fórmula no tiene variables (es una operación numérica directa).")

        resultado_expr = expr.subs(valores)
        resultado_num = resultado_expr.evalf()

        st.markdown('<hr class="compact-divider">', unsafe_allow_html=True)
        st.subheader("2. Resultado")

        st.latex(sp.latex(expr))

        try:
            valor_final = float(resultado_num)
            st.success(f"**Resultado:** {valor_final:g}")
        except TypeError:
            st.success(f"**Resultado:** {resultado_num}")

    except Exception as e:
        st.error(f"No se pudo entender la fórmula. Revisa que esté bien escrita.\n\n**Detalle:** {e}")
