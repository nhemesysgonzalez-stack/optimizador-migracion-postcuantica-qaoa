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

st.set_page_config(page_title="Suite Cuántica PQC · Migración Post-Cuántica (QAOA)", page_icon="🛡️", layout="wide")

st.markdown("""
<style>
    div[data-testid="stMetric"] {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        padding: 14px 16px;
        border-radius: 10px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }
    .stButton>button[kind="primary"] {
        border-radius: 8px;
        font-weight: 600;
        padding: 0.6rem 1rem;
    }
</style>
""", unsafe_allow_html=True)

st.title("🛡️ Suite Cuántica de Migración Post-Cuántica (PQC - QAOA)")
st.markdown(
    "**Priorización de Inventario Criptográfico (CBOM) ante el horizonte Q-Day 2027 (IA + Computación Cuántica).**  \n"
    "*Multi-Sector · Válido para marcos regulatorios de Europa (NIS2 / DORA) y Latinoamérica · Privacidad Zero-Storage.*"
)

with st.sidebar:
    st.header("⚙️ Parámetros de Riesgo y SLA")
    currency = st.selectbox("Divisa de reporte", ["€ (EUR)", "$ (USD)"], index=0)
    sym = "€" if "EUR" in currency else "$"
    budget_keur = st.slider(f"Presupuesto Anual de Migración PQC (miles {sym})", 60, 240, 135, 5, help="Capital máximo disponible este año.")
    max_latency_ms = st.slider("Presupuesto Máximo de Latencia Red PQC (+ms)", 4.0, 25.0, 11.5, 0.5, help="Sobrecarga máxima de red permitida por algoritmos NIST PQC.")
    reg_framework = st.selectbox(
        "Marco Regulatorio y Sanciones",
        ["Europa (NIS2 / DORA - Estricto 1.35x)", "Latinoamérica (Banca / Infraestructura Crítica 1.20x)", "Estándar Corporativo Global (1.00x)"],
    )
    reg_mult = 1.35 if "Europa" in reg_framework else (1.20 if "Latinoamérica" in reg_framework else 1.00)
    ai_accel = st.slider("Factor Aceleración IA sobre Cifrado Clásico (Meta 2027)", 1.00, 1.50, 1.20, 0.05)
    seed = st.number_input("Semilla reproducible (QAOA y Monte Carlo)", 1, 999, 42)
    run_btn = st.button("🚀 Ejecutar Priorización Cuántica QAOA + Monte Carlo", type="primary", use_container_width=True)

col_t1, col_t2 = st.columns([3, 1])
with col_t1:
    st.subheader("1. Inventario Criptográfico de Activos Críticos (CBOM)")
    st.caption("Edita directamente cualquier celda o sube el inventario CSV de tu empresa (100% en memoria RAM).")
with col_t2:
    default_df = get_default_cbom()
    st.download_button("📥 Descargar Plantilla CBOM (.csv)", data=default_df.to_csv(index=False).encode("utf-8"), file_name="plantilla_cbom_pqc.csv", mime="text/csv", use_container_width=True)

uploaded_csv = st.file_uploader("Subir inventario CBOM propio en CSV", type=["csv"], label_visibility="collapsed")
base_df = pd.read_csv(uploaded_csv) if uploaded_csv is not None else default_df
edited_df = st.data_editor(base_df, use_container_width=True, num_rows="dynamic")


if run_btn or "pqc_results" not in st.session_state:
    with st.spinner("⚛️ Ejecutando circuito cuántico QAOA (IBM Qiskit), benchmark MILP y 1.000 escenarios Monte Carlo..."):
        t0 = time.perf_counter()
        scored_df = compute_asset_risk_scores(edited_df, reg_mult, ai_accel)
        sel_trad = solve_traditional_greedy(scored_df, budget_keur, max_latency_ms)
        sel_milp = solve_classical_milp(scored_df, budget_keur, max_latency_ms)
        sel_qaoa = solve_quantum_qaoa(scored_df, budget_keur, max_latency_ms, seed=int(seed))
        eval_trad, eval_milp, eval_qaoa = evaluate_portfolio(scored_df, sel_trad), evaluate_portfolio(scored_df, sel_milp), evaluate_portfolio(scored_df, sel_qaoa)
        mc_trad, mc_qaoa = run_monte_carlo_qday(scored_df, sel_trad, 1000, int(seed)), run_monte_carlo_qday(scored_df, sel_qaoa, 1000, int(seed))
        elapsed = round(time.perf_counter() - t0, 2)
        st.session_state["pqc_results"] = {"scored_df": scored_df, "sel_trad": sel_trad, "sel_milp": sel_milp, "sel_qaoa": sel_qaoa, "eval_trad": eval_trad, "eval_milp": eval_milp, "eval_qaoa": eval_qaoa, "mc_trad": mc_trad, "mc_qaoa": mc_qaoa, "elapsed": elapsed}
    if run_btn:
        st.toast(f"✅ Optimización QAOA completada en {elapsed}s", icon="⚛️")

res = st.session_state["pqc_results"]
scored_df, eval_trad, eval_milp, eval_qaoa = res["scored_df"], res["eval_trad"], res["eval_milp"], res["eval_qaoa"]

st.divider()
st.subheader(f"2. Panel Ejecutivo de Mitigación de Riesgo Post-Cuántico (Cómputo: {res['elapsed']}s)")
st.caption("Pasa el cursor sobre el icono (?) de cada tarjeta para ver su explicación ejecutiva.")

ahorro_keur = round(eval_qaoa["riesgo_mitigado_keur"] - eval_trad["riesgo_mitigado_keur"], 2)
brecha_keur = round(eval_qaoa["riesgo_mitigado_keur"] - eval_milp["riesgo_mitigado_keur"], 2)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Ahorro en Riesgo vs. Tradicional", f"+{ahorro_keur:,.2f} k{sym}", delta=f"Brecha vs. MILP: {brecha_keur:+.2f} k{sym}", help="Multas (NIS2/DORA) y robo de secretos evitados frente a empezar por lo más barato.")
c2.metric("Exposición Total Neutralizada", f"{eval_qaoa['riesgo_mitigado_keur']:,.2f} k{sym}", delta=f"Retorno: {eval_qaoa['roi_riesgo']}x por {sym} invertido", help="Valor total de secretos blindados en Fase 1 y retorno por unidad monetaria invertida.")
c3.metric("Presupuesto y Latencia SLA", f"{eval_qaoa['inversion_keur']:,.1f}/{budget_keur} k{sym} · {eval_qaoa['latencia_total_ms']} ms", delta=f"{eval_qaoa['activos_migrados']} de {len(scored_df)} sistemas blindados", help="Respeta al céntimo el presupuesto y el límite máximo de retraso en red (+ms).")
c4.metric("Dependencias Criptográficas Rotas", f"{eval_qaoa['dependencias_rotas']}", delta=f"{eval_qaoa['dependencias_rotas'] - eval_trad['dependencias_rotas']} vs. Tradicional", delta_color="inverse", help="0 significa que ninguna aplicación quedó sin su certificado raíz (PKI) o VPN blindados.")

tab1, tab2, tab3 = st.tabs(["📋 Hoja de Ruta Priorizada (NIST PQC)", "📊 Comparativa Cuántica & Monte Carlo Q-Day", "📄 Informe Ejecutivo para Dirección"])

with tab1:
    roadmap_df = scored_df[["ID", "Activo Crítico", "Sector", "Cifrado Actual", "Estándar NIST PQC", "Coste Migración (k€)", "Latencia PQC (+ms)", "Riesgo Expuesto (k€)"]].copy()
    roadmap_df["Enfoque Tradicional"] = ["Migrar" if x == 1 else "Posponer" for x in res["sel_trad"]]
    roadmap_df["Plan Óptimo QAOA"] = ["✅ MIGRAR FASE 1" if x == 1 else "⏳ Fase 2" for x in res["sel_qaoa"]]
    st.dataframe(roadmap_df, use_container_width=True, hide_index=True)

with tab2:
    col_g1, col_g2 = st.columns(2)
    with col_g1:
        fig_bar = go.Figure(data=[
            go.Bar(name="Tradicional", x=["Riesgo Mitigado (k)", "Riesgo Residual (k)"], y=[eval_trad["riesgo_mitigado_keur"], eval_trad["riesgo_residual_keur"]], marker_color="#94a3b8"),
            go.Bar(name="Solver MILP", x=["Riesgo Mitigado (k)", "Riesgo Residual (k)"], y=[eval_milp["riesgo_mitigado_keur"], eval_milp["riesgo_residual_keur"]], marker_color="#0ea5e9"),
            go.Bar(name="IBM Qiskit QAOA", x=["Riesgo Mitigado (k)", "Riesgo Residual (k)"], y=[eval_qaoa["riesgo_mitigado_keur"], eval_qaoa["riesgo_residual_keur"]], marker_color="#10b981"),
        ])
        fig_bar.update_layout(title="Mitigación de Exposición Q-Day por Método", barmode="group", height=380)
        st.plotly_chart(fig_bar, use_container_width=True)
    with col_g2:
        fig_mc = go.Figure()
        fig_mc.add_trace(go.Histogram(x=res["mc_trad"], name="Pérdida Esperada (Tradicional)", opacity=0.65, marker_color="#ef4444"))
        fig_mc.add_trace(go.Histogram(x=res["mc_qaoa"], name="Pérdida Esperada (QAOA)", opacity=0.75, marker_color="#10b981"))
        p50_q, p95_q = float(np.percentile(res["mc_qaoa"], 50)), float(np.percentile(res["mc_qaoa"], 95))
        fig_mc.update_layout(title=f"Monte Carlo Q-Day (1.000 escenarios) | P50 QAOA: {p50_q:,.1f}k{sym} · P95: {p95_q:,.1f}k{sym}", barmode="overlay", xaxis_title=f"Pérdida Financiera Residual (miles {sym})", height=380)
        st.plotly_chart(fig_mc, use_container_width=True)

with tab3:
    migrated_list = roadmap_df[roadmap_df["Plan Óptimo QAOA"] == "✅ MIGRAR FASE 1"]
    report_md = f"""# INFORME EJECUTIVO DE MIGRACIÓN POST-CUÁNTICA (NIST PQC)
- **Marco Regulatorio:** {reg_framework}
- **Presupuesto Invertido:** {eval_qaoa['inversion_keur']} k{sym} de {budget_keur} k{sym}
- **Latencia Red Añadida:** +{eval_qaoa['latencia_total_ms']} ms (SLA máximo: {max_latency_ms} ms)
- **Riesgo Neutralizado (QAOA):** {eval_qaoa['riesgo_mitigado_keur']:,.2f} k{sym} (+{ahorro_keur:,.2f} k{sym} vs. tradicional)
- **Dependencias Rotas:** {eval_qaoa['dependencias_rotas']}

## Activos Priorizados Fase 1
{migrated_list[['ID', 'Activo Crítico', 'Estándar NIST PQC', 'Coste Migración (k€)', 'Latencia PQC (+ms)']].to_markdown(index=False)}
"""
    st.markdown(report_md)
    st.download_button("📄 Descargar Informe Ejecutivo (.md)", data=report_md.encode("utf-8"), file_name="informe_migracion_pqc.md", mime="text/markdown")
