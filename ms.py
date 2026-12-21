import sympy as sp
import streamlit as st

st.set_page_config(page_title="Creador de Formulas")

if "formula_input" not in st.session_state:
    st.session_state.formula_input = "(a + b) * c / 2"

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

st.title("Creador de Formulas Matematicas")
st.write("Escribe cualquier formula usando letras o palabras como variables y asignales el valor que quieras.")

col_exp, col_btn = st.columns([3, 1])
with col_exp:
    exponente_sel = st.selectbox(
        "Exponente",
        options=["^2", "^3", "^4", "^5", "^(1/2)", "^(-1)"],
    )
with col_btn:
    st.write("")
    if st.button("Insertar exponente"):
        st.session_state.formula_input = f"{st.session_state.formula_input}{exponente_sel}"
        st.rerun()

formula_input = st.text_input(
    "Escribe tu formula:",
    key="formula_input",
)

if formula_input.strip():
    try:
        # SymPy acepta ^ como potencia cuando se usa parse_expr con transformaciones
        from sympy.parsing.sympy_parser import (
            convert_xor,
            implicit_multiplication_application,
            parse_expr,
            standard_transformations,
        )

        transformaciones = standard_transformations + (
            implicit_multiplication_application,
            convert_xor,
        )
        expr = parse_expr(formula_input, transformations=transformaciones)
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
            st.info("Tu formula no tiene variables (es una operacion numerica directa).")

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
        st.error(f"No se pudo entender la formula. Revisa que este bien escrita.\n\n**Detalle:** {e}")
