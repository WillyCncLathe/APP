import streamlit as st

# Configuración optimizada para móvil
st.set_page_config(page_title="Willi CNC Factory PRO", layout="centered")

st.title("🏭 Willi CNC Factory PRO")
st.subheader("Configurador con Retiradas a Home")

# --- 1. CONFIGURACIÓN INICIAL ---
with st.expander("📦 Material y Seguridad", expanded=True):
    col_b1, col_b2 = st.columns(2)
    with col_b1:
        dia_bruto = st.number_input("Diámetro Bruto (X)", value=65.0)
        largo_pieza = st.number_input("Largo Total", value=80.0)
    with col_b2:
        x_seguridad = st.number_input("X Seguridad", value=dia_bruto + 5.0)
        z_seguridad = st.number_input("Z Seguridad", value=2.0)

# --- 2. GESTOR DE OPERACIONES ---
orden_mecanizado = st.multiselect(
    "Selecciona y ordena tus ciclos:",
    ["Tope de Barra", "Refrentado", "Cilindrado G71", "Perforado G74", "Ranurado G75", "Tronzado"],
    default=["Tope de Barra", "Refrentado", "Cilindrado G71", "Ranurado G75", "Tronzado"]
)

datos = {}

# --- 3. FORMULARIOS (MM) ---
for op in orden_mecanizado:
    st.divider()
    st.markdown(f"### 🛠️ {op}")
    
    if op == "Tope de Barra":
        c1, c2 = st.columns(2)
        datos['t_hta'] = c1.text_input("Hta. Tope", "T0101", key="t_tp")
        datos['t_z'] = c2.number_input("Z del Tope", value=0.0, key="z_tp")

    elif op == "Refrentado":
        c1, c2, c3 = st.columns(3)
        datos['ref_t'] = c1.text_input("Hta. Refrentar", "T0303", key="t_rf")
        datos['ref_s'] = c2.number_input("RPM", value=800, key="s_rf")
        datos['ref_f'] = c3.number_input("Avance F", value=0.15, key="f_rf")

    elif op == "Cilindrado G71":
        c1, c2 = st.columns(2)
        datos['c_t'] = c1.text_input("Hta. Exterior", "T0303", key="t_cl")
        datos['c_x_f'] = c2.number_input("X Final", value=50.0, key="x_cl")
        datos['c_z_f'] = st.number_input("Z Final", value=-40.0, key="z_cl")
        datos['c_u'] = st.number_input("Pasada U", value=1.5, key="u_cl")

    elif op == "Perforado G74":
        c1, c2 = st.columns(2)
        datos['p_t'] = c1.text_input("Hta. Broca", "T0505", key="t_pf")
        datos['p_z'] = c2.number_input("Z Profundidad", value=-30.0, key="z_pf")
        datos['p_q'] = st.number_input("Picoteo Q (mm)", value=3.0, key="q_pf")

    elif op == "Ranurado G75":
        c1, c2 = st.columns(2)
        datos['r_t'] = c1.text_input("Hta. Ranurar", "T0202", key="t_rn")
        datos['r_x_f'] = c2.number_input("X Fondo", value=55.0, key="x_rn")
        c3, c4 = st.columns(2)
        datos['r_z_i'] = c3.number_input("Z Inicio", value=-10.0, key="zi_rn")
        datos['r_z_f'] = c4.number_input("Z Final", value=-25.0, key="zf_rn")
        datos['r_q'] = st.number_input("Paso Z (mm)", value=3.5, key="q_rn")

    elif op == "Tronzado":
        c1, c2 = st.columns(2)
        datos['tr_t'] = c1.text_input("Hta. Tronzar", "T0202", key="t_tr")
        datos['tr_id'] = c2.number_input("Diámetro Agujero", value=30.0, key="id_tr")
        datos['tr_s_seg'] = st.number_input("RPM Caída", value=220, key="s_tr")

# --- 4. GENERADOR DE CÓDIGO CON RETIRADAS ---
st.divider()
st.subheader("📄 Programa .NC (Retirada a Home)")

gcode = f"%\nO0001 (WILLI MASTER HOME)\nG21 G40 G99;\n"

for op in orden_mecanizado:
    if op == "Tope de Barra":
        gcode += f"\n({op.upper()})\n{datos['t_hta']};\nG0 X150.0 Z100.0;\nG0 Z{datos['t_z']};\nM00 (JALAR BARRA);\nG28 U0 W0; (RETIRADA)\n"
    
    elif op == "Refrentado":
        gcode += f"\n({op.upper()})\n{datos['ref_t']};\nM03 S{datos['ref_s']} M08;\nG0 X{dia_bruto + 2} Z0.2;\nG1 X-1.0 F{datos['ref_f']};\nG0 X{x_seguridad};\nG28 U0 W0; (RETIRADA)\n"
    
    elif op == "Cilindrado G71":
        gcode += f"\n({op.upper()})\n{datos['c_t']};\nG0 X{dia_bruto + 2} Z2.0;\nG71 U{datos['c_u']} R0.5;\nG71 P10 Q20 U0.2 W0.1 F0.2;\nN10 G0 X{datos['c_x_f']};\nG1 Z{datos['c_z_f']};\nN20 G1 X{dia_bruto + 2};\nG28 U0 W0; (RETIRADA)\n"

    elif op == "Perforado G74":
        q_mic = int(datos['p_q'] * 1000)
        gcode += f"\n({op.upper()})\n{datos['p_t']};\nG0 X0 Z2.0;\nG74 R1.0;\nG74 Z{datos['p_z']} Q{q_mic} F0.08;\nG28 U0 W0; (RETIRADA)\n"

    elif op == "Ranurado G75":
        q_mic_r = int(datos['r_q'] * 1000)
        gcode += f"\n({op.upper()})\n{datos['r_t']};\nG0 X{dia_bruto + 2} Z{datos['r_z_i']};\nG75 R1.0;\nG75 X{datos['r_x_f'] + 0.4} Z{datos['r_z_f']} P1000 Q{q_mic_r} F0.08;\nG28 U0 W0; (RETIRADA)\n"

    elif op == "Tronzado":
        z_tr = -(largo_pieza + 4.0)
        gcode += f"\n({op.upper()})\n{datos['tr_t']};\nG0 X{x_seguridad} Z{z_tr};\nG1 X{dia_bruto} F0.1;\nS{datos['tr_s_seg']};\nG1 X{datos['tr_id'] - 5} F0.04;\nG28 U0 W0; (FINAL)\n"

gcode += f"\nM30\n%"

st.code(gcode, language="gcode")

# Botón de descarga con estilo para móvil
st.download_button(
    label="💾 DESCARGAR PROGRAMA .NC",
    data=gcode,
    file_name="WILLI_HOME.NC",
    use_container_width=True,
    type="primary"
)