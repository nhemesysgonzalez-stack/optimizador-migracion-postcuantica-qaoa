import io
import time
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from src.pqc_engine import (
    get_default_cbom,
    compute_asset_risk_scores,
    solve_traditional_greedy,
    solve_classical_milp,
    solve_quantum_qaoa,
    evaluate_portfolio,
    run_monte_carlo_qday,
)

st.set_page_config(page_title="PQC Quantum Cockpit · Migración Post-Cuántica", page_icon="🛡️", layout="wide")

st.markdown("""
<style>
    .hero-banner {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 60%, #0f4c81 100%);
        color: #f8fafc;
        padding: 24px 28px;
        border-radius: 14px;
        border-left: 6px solid #10b981;
        margin-bottom: 18px;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.15);
    }
    .hero-banner h1 { color: #ffffff; font-size: 1.85rem; margin: 0 0 6px 0; }
    .hero-banner p { color: #cbd5e1; font-size: 0.98rem; margin: 0 0 12px 0; }
    .badge {
        display: inline-block; background: rgba(16, 185, 129, 0.18); color: #6ee7b7;
        border: 1px solid rgba(16, 185, 129, 0.4); padding: 3px 10px; border-radius: 20px;
        font-size: 0.78rem; font-weight: 600; margin-right: 8px;
    }
    div[data-testid="stMetric"] {
        background: #ffffff; border: 1px solid #e2e8f0; border-top: 4px solid #0f4c81;
        padding: 14px 16px; border-radius: 10px; box-shadow: 0 2px 6px rgba(0,0,0,0.04);
    }
    .guide-box {
        background-color: #f1f5f9; border-left: 4px solid #0284c7;
        padding: 12px 16px; border-radius: 6px; font-size: 0.9rem; color: #1e293b; margin-bottom: 12px;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data(show_spinner=False)
def run_full_pqc_pipeline(df_json: str, budget: float, max_lat: float, reg_m: float, ai_a: float, s: int):
    t0 = time.perf_counter()
    df_in = pd.read_json(io.StringIO(df_json), orient="split")
    scored_df = compute_asset_risk_scores(df_in, reg_m, ai_a)
    sel_trad = solve_traditional_greedy(scored_df, budget, max_lat)
    sel_milp = solve_classical_milp(scored_df, budget, max_lat)
    sel_qaoa = solve_quantum_qaoa(scored_df, budget, max_lat, seed=s)
    eval_trad, eval_milp, eval_qaoa = evaluate_portfolio(scored_df, sel_trad), evaluate_portfolio(scored_df, sel_milp), evaluate_portfolio(scored_df, sel_qaoa)
    mc_trad, mc_qaoa = run_monte_carlo_qday(scored_df, sel_trad, 1000, s), run_monte_carlo_qday(scored_df, sel_qaoa, 1000, s)
    return scored_df, sel_trad, sel_milp, sel_qaoa, eval_trad, eval_milp, eval_qaoa, mc_trad, mc_qaoa, round(time.perf_counter() - t0, 2)

st.markdown("""
<div class="hero-banner">
    <h1>🛡️ PQC Quantum Cockpit · Planificador de Migración Post-Cuántica</h1>
    <p>Priorización matemática de activos críticos ante la amenaza combinada de IA + Computación Cuántica (Horizonte Q-Day 2027).</p>
    <span class="badge">Estándares NIST FIPS 203 / 204</span>
    <span class="badge">IBM Qiskit QAOA + Benchmark MILP</span>
    <span class="badge">Europa (NIS2/DORA) & Latinoamérica</span>
    <span class="badge">Privacidad Zero-Storage</span>
</div>
""", unsafe_allow_html=True)

with st.expander("📖 Guía Rápida de Uso e Interpretación (Haz clic aquí si es tu primera vez)", expanded=True):
    g1, g2, g3 = st.columns(3)
    with g1:
        st.markdown("**1. ¿Para qué sirve esta herramienta?**\nImpulsa la **Criptoagilidad** de tu organización: como ninguna empresa puede actualizar todos sus sistemas cifrados a la vez, esta plataforma decide **qué activos blindar este año** con tu presupuesto y límite de velocidad de red para evitar multas y el robo de secretos a largo plazo (*Harvest Now, Decrypt Later*).")

    with g2:
        st.markdown("**2. ¿Cómo leer el Inventario (CBOM)?**\n- **Vida Secreto:** Años que los datos deben seguir confidenciales.\n- **Latencia PQC (+ms):** Milisegundos extra que añade el nuevo cifrado cuántico.\n- **Depende de:** Si un sistema usa un certificado raíz (`ACT-04`) o VPN (`ACT-03`), debe migrarse junto a su base.")
    with g3:
        st.markdown("**3. ¿Cómo interpretar los Resultados?**\nComparamos el método tradicional (empezar por lo más barato) frente a **IBM Qiskit QAOA**. Un valor de **0 en Dependencias Rotas** y un **Ahorro en verde (+)** confirman que tu inversión blinda primero lo más crítico sin dejar brechas.")

with st.sidebar:
    st.header("🎛️ Centro de Control CISO")
    currency = st.selectbox("Divisa de reporte", ["€ (EUR)", "$ (USD)"], index=0)
    sym = "€" if "EUR" in currency else "$"
    budget_keur = st.slider(f"Presupuesto Anual de Migración (miles {sym})", 60, 240, 135, 5, help="Capital máximo disponible este año para migrar sistemas.")
    max_latency_ms = st.slider("Límite Máximo de Latencia Red (+ms)", 4.0, 25.0, 11.5, 0.5, help="Sobrecarga máxima de red permitida por los nuevos algoritmos NIST PQC.")
    reg_framework = st.selectbox("Marco Regulatorio y Sanciones", ["Europa (NIS2 / DORA - Estricto 1.35x)", "Latinoamérica (Banca / Infraestructura Crítica 1.20x)", "Estándar Corporativo Global (1.00x)"])
    reg_mult = 1.35 if "Europa" in reg_framework else (1.20 if "Latinoamérica" in reg_framework else 1.00)
    ai_accel = st.slider("Factor Aceleración IA (Meta 2027)", 1.00, 1.50, 1.20, 0.05, help="Adelanto de riesgo por ataques criptoanalíticos asistidos por IA.")
    seed = st.number_input("Semilla reproducible", 1, 999, 42)
    run_btn = st.button("🚀 Recalcular Plan Cuántico QAOA", type="primary", use_container_width=True)


col_t1, col_t2 = st.columns([3, 1])
with col_t1:
    st.subheader("1. Inventario Criptográfico de Activos Críticos (CBOM)")
    st.caption("Modifica cualquier valor directamente en la tabla o sube el inventario CSV de tu organización (procesamiento 100% en memoria RAM).")
with col_t2:
    default_df = get_default_cbom()
    st.download_button("📥 Descargar Plantilla CBOM (.csv)", data=default_df.to_csv(index=False).encode("utf-8"), file_name="plantilla_cbom_pqc.csv", mime="text/csv", use_container_width=True)

uploaded_csv = st.file_uploader("Subir inventario CBOM propio en CSV", type=["csv"], label_visibility="collapsed")
base_df = pd.read_csv(uploaded_csv) if uploaded_csv is not None else default_df
edited_df = st.data_editor(base_df, use_container_width=True, num_rows="dynamic")

with st.spinner("⚛️ Ejecutando optimización cuántica QAOA, solver exacto MILP y simulación Monte Carlo..."):
    scored_df, sel_trad, sel_milp, sel_qaoa, eval_trad, eval_milp, eval_qaoa, mc_trad, mc_qaoa, elapsed = run_full_pqc_pipeline(
        edited_df.to_json(orient="split"), float(budget_keur), float(max_latency_ms), float(reg_mult), float(ai_accel), int(seed)
    )
if run_btn:
    st.toast(f"✅ Plan cuántico actualizado en {elapsed}s", icon="⚛️")

st.divider()
st.subheader(f"2. Indicadores Ejecutivos de Mitigación de Riesgo (Cómputo: {elapsed}s)")

ahorro_keur = round(eval_qaoa["riesgo_mitigado_keur"] - eval_trad["riesgo_mitigado_keur"], 2)
brecha_keur = round(eval_qaoa["riesgo_mitigado_keur"] - eval_milp["riesgo_mitigado_keur"], 2)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Ahorro en Riesgo vs. Tradicional", f"+{ahorro_keur:,.2f} k{sym}", delta=f"Brecha vs. MILP: {brecha_keur:+.2f} k{sym}", help="Pérdidas y multas evitadas gracias a priorizar con QAOA frente a empezar por lo más barato.")
c2.metric("Exposición Total Neutralizada", f"{eval_qaoa['riesgo_mitigado_keur']:,.2f} k{sym}", delta=f"Retorno: {eval_qaoa['roi_riesgo']}x por {sym} invertido", help="Valor total de los secretos blindados en Fase 1 y eficiencia de cada unidad monetaria invertida.")
c3.metric("Presupuesto y Latencia SLA", f"{eval_qaoa['inversion_keur']:,.1f}/{budget_keur} k{sym} · {eval_qaoa['latencia_total_ms']} ms", delta=f"{eval_qaoa['activos_migrados']} de {len(scored_df)} sistemas blindados", help="Garantiza que no se supera el presupuesto anual ni el retraso máximo permitido en red.")
c4.metric("Dependencias Criptográficas Rotas", f"{eval_qaoa['dependencias_rotas']}", delta=f"{eval_qaoa['dependencias_rotas'] - eval_trad['dependencias_rotas']} vs. Tradicional", delta_color="inverse", help="0 indica que ningún sistema crítico quedó sin su certificado raíz (PKI) o VPN protegidos.")

tab1, tab2, tab3 = st.tabs(["📋 Hoja de Ruta Priorizada (NIST PQC)", "📊 Auditoría Cuántica & Monte Carlo Q-Day", "📄 Informe Ejecutivo para Dirección"])

with tab1:
    st.markdown('<div class="guide-box"><b>Cómo leer esta tabla:</b> La columna <b>Riesgo Expuesto</b> muestra el coste financiero real si un atacante captura hoy esos datos y los descifra en 2027. La columna <b>Plan Óptimo QAOA</b> marca en verde los sistemas que debes migrar primero este año.</div>', unsafe_allow_html=True)
    roadmap_df = scored_df[["ID", "Activo Crítico", "Sector", "Cifrado Actual", "Estándar NIST PQC", "Coste Migración (k€)", "Latencia PQC (+ms)", "Riesgo Expuesto (k€)", "Depende de"]].copy()
    roadmap_df = roadmap_df.rename(columns={"Coste Migración (k€)": f"Coste Migración (k{sym})", "Riesgo Expuesto (k€)": f"Riesgo Expuesto (k{sym})"})
    roadmap_df["Enfoque Tradicional"] = ["Migrar" if x == 1 else "Posponer" for x in sel_trad]
    roadmap_df["Plan Óptimo QAOA"] = ["✅ MIGRAR FASE 1" if x == 1 else "⏳ Fase 2" for x in sel_qaoa]
    st.dataframe(roadmap_df, use_container_width=True, hide_index=True)

with tab2:
    st.markdown('<div class="guide-box"><b>Cómo interpretar estos gráficos:</b> A la izquierda, la barra verde (<b>IBM Qiskit QAOA</b>) maximiza el riesgo neutralizado igualando al solver exacto MILP. A la derecha, cuanto más a la izquierda esté la curva verde en <b>Monte Carlo</b>, menor es la pérdida financiera probable de la empresa.</div>', unsafe_allow_html=True)
    col_g1, col_g2 = st.columns(2)
    with col_g1:
        fig_bar = go.Figure(data=[
            go.Bar(name="Tradicional", x=[f"Riesgo Mitigado (k{sym})", f"Riesgo Residual (k{sym})"], y=[eval_trad["riesgo_mitigado_keur"], eval_trad["riesgo_residual_keur"]], marker_color="#94a3b8"),
            go.Bar(name="Solver MILP", x=[f"Riesgo Mitigado (k{sym})", f"Riesgo Residual (k{sym})"], y=[eval_milp["riesgo_mitigado_keur"], eval_milp["riesgo_residual_keur"]], marker_color="#0284c7"),
            go.Bar(name="IBM Qiskit QAOA", x=[f"Riesgo Mitigado (k{sym})", f"Riesgo Residual (k{sym})"], y=[eval_qaoa["riesgo_mitigado_keur"], eval_qaoa["riesgo_residual_keur"]], marker_color="#10b981"),
        ])
        fig_bar.update_layout(title="Mitigación de Exposición Q-Day por Método", barmode="group", height=380, plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_bar, use_container_width=True)
    with col_g2:
        fig_mc = go.Figure()
        fig_mc.add_trace(go.Histogram(x=mc_trad, name="Pérdida Esperada (Tradicional)", opacity=0.65, marker_color="#ef4444"))
        fig_mc.add_trace(go.Histogram(x=mc_qaoa, name="Pérdida Esperada (QAOA)", opacity=0.75, marker_color="#10b981"))
        p50_q, p95_q = float(np.percentile(mc_qaoa, 50)), float(np.percentile(mc_qaoa, 95))
        fig_mc.update_layout(title=f"Monte Carlo Q-Day (1.000 escenarios) | P50 QAOA: {p50_q:,.1f}k{sym} · P95: {p95_q:,.1f}k{sym}", barmode="overlay", xaxis_title=f"Pérdida Financiera Residual Estimada (miles {sym})", height=380, plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_mc, use_container_width=True)

with tab3:
    st.markdown('<div class="guide-box"><b>Resumen Ejecutivo:</b> Este documento traduce los cálculos cuánticos a lenguaje de negocio para justificar el presupuesto de ciberseguridad ante Dirección General o Comité de Riesgos.</div>', unsafe_allow_html=True)
    migrated_list = roadmap_df[roadmap_df["Plan Óptimo QAOA"] == "✅ MIGRAR FASE 1"]
    report_md = f"""# INFORME EJECUTIVO DE MIGRACIÓN POST-CUÁNTICA (NIST PQC)
- **Marco Regulatorio:** {reg_framework}
- **Presupuesto Invertido:** {eval_qaoa['inversion_keur']} k{sym} de {budget_keur} k{sym}
- **Latencia Red Añadida:** +{eval_qaoa['latencia_total_ms']} ms (SLA máximo: {max_latency_ms} ms)
- **Riesgo Neutralizado (QAOA):** {eval_qaoa['riesgo_mitigado_keur']:,.2f} k{sym} (+{ahorro_keur:,.2f} k{sym} vs. tradicional)
- **Dependencias Rotas:** {eval_qaoa['dependencias_rotas']}

## Activos Priorizados Fase 1
{migrated_list[['ID', 'Activo Crítico', 'Estándar NIST PQC', f'Coste Migración (k{sym})', 'Latencia PQC (+ms)']].to_markdown(index=False)}
"""
    st.markdown(report_md)
    st.download_button("📄 Descargar Informe Ejecutivo (.md)", data=report_md.encode("utf-8"), file_name="informe_migracion_pqc.md", mime="text/markdown")


st.divider()
st.info(
    "⚖️ **Aviso de Honestidad Técnica y Doble Verificación:** Este simulador es una herramienta cuantitativa de apoyo a la decisión estratégica. "
    "No sustituye una auditoría criptográfica formal de código o red (CBOM real), pruebas de estrés en laboratorio ni el criterio de ingenieros de ciberseguridad certificados. "
    "Se recomienda **doble verificación técnica y validación en entorno de preproducción** antes de ejecutar cualquier migración criptográfica."
)
