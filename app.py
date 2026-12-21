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

st.set_page_config(
    page_title="Optimizador Migración Post-Cuántica (PQC + QAOA)",
    page_icon="🛡️",
    layout="wide",
)

st.title("🛡️ Optimizador Cuántico de Migración Post-Cuántica (PQC - QAOA)")
st.markdown(
    "**Priorización de Inventario Criptográfico (CBOM) ante el horizonte Q-Day 2027 (IA + Computación Cuántica).**  \n"
    "*Multi-Sector · Válido para marcos regulatorios de Europa (NIS2 / DORA) y Latinoamérica · Privacidad Zero-Storage.*"
)

with st.sidebar:
    st.header("⚙️ Parámetros de Riesgo y Presupuesto")
    currency = st.selectbox("Divisa de reporte", ["€ (EUR)", "$ (USD)"], index=0)
    sym = "€" if "EUR" in currency else "$"

    budget_keur = st.slider(
        f"Presupuesto Anual de Migración PQC (miles {sym})",
        min_value=60,
        max_value=240,
        value=135,
        step=5,
    )
    reg_framework = st.selectbox(
        "Marco Regulatorio y Sanciones",
        [
            "Europa (NIS2 / DORA - Estricto 1.35x)",
            "Latinoamérica (Banca / Infraestructura Crítica 1.20x)",
            "Estándar Corporativo Global (1.00x)",
        ],
    )
    reg_mult = 1.35 if "Europa" in reg_framework else (1.20 if "Latinoamérica" in reg_framework else 1.00)

    ai_accel = st.slider(
        "Factor Aceleración IA sobre Cifrado Clásico (Meta 2027)",
        min_value=1.00,
        max_value=1.50,
        value=1.20,
        step=0.05,
    )
    seed = st.number_input("Semilla reproducible (QAOA y Monte Carlo)", min_value=1, max_value=999, value=42)
    run_btn = st.button("🚀 Ejecutar Priorización Cuántica QAOA + Monte Carlo", type="primary", use_container_width=True)

st.subheader("1. Inventario Criptográfico de Activos Críticos (CBOM Editable)")
st.caption("Edita costes, vidas útiles o impactos directamente en la tabla para simular tu propia organización.")
edited_df = st.data_editor(get_default_cbom(), use_container_width=True, num_rows="dynamic")

if run_btn or "pqc_results" not in st.session_state:
    scored_df = compute_asset_risk_scores(edited_df, reg_mult, ai_accel)
    sel_trad = solve_traditional_greedy(scored_df, budget_keur)
    sel_milp = solve_classical_milp(scored_df, budget_keur)
    sel_qaoa = solve_quantum_qaoa(scored_df, budget_keur, seed=int(seed))

    eval_trad = evaluate_portfolio(scored_df, sel_trad)
    eval_milp = evaluate_portfolio(scored_df, sel_milp)
    eval_qaoa = evaluate_portfolio(scored_df, sel_qaoa)

    mc_trad = run_monte_carlo_qday(scored_df, sel_trad, n_sims=1000, seed=int(seed))
    mc_qaoa = run_monte_carlo_qday(scored_df, sel_qaoa, n_sims=1000, seed=int(seed))

    st.session_state["pqc_results"] = {
        "scored_df": scored_df,
        "sel_trad": sel_trad,
        "sel_milp": sel_milp,
        "sel_qaoa": sel_qaoa,
        "eval_trad": eval_trad,
        "eval_milp": eval_milp,
        "eval_qaoa": eval_qaoa,
        "mc_trad": mc_trad,
        "mc_qaoa": mc_qaoa,
    }

res = st.session_state["pqc_results"]
scored_df = res["scored_df"]
eval_trad = res["eval_trad"]
eval_milp = res["eval_milp"]
eval_qaoa = res["eval_qaoa"]

st.divider()
st.subheader("2. Panel Ejecutivo de Mitigación de Riesgo Post-Cuántico")

ahorro_riesgo_keur = round(eval_qaoa["riesgo_mitigado_keur"] - eval_trad["riesgo_mitigado_keur"], 2)
brecha_milp_keur = round(eval_qaoa["riesgo_mitigado_keur"] - eval_milp["riesgo_mitigado_keur"], 2)

c1, c2, c3, c4 = st.columns(4)
c1.metric(
    "Riesgo Adicional Mitigado vs. Tradicional",
    f"+{ahorro_riesgo_keur:,.2f} k{sym}",
    delta=f"Brecha vs. MILP: {brecha_milp_keur:+.2f} k{sym}",
)
c2.metric(
    "Exposición Total Neutralizada (QAOA)",
    f"{eval_qaoa['riesgo_mitigado_keur']:,.2f} k{sym}",
    delta=f"ROI Riesgo: {eval_qaoa['roi_riesgo']}x por {sym} invertido",
)
c3.metric(
    "Presupuesto Utilizado / Límite",
    f"{eval_qaoa['inversion_keur']:,.1f} / {budget_keur} k{sym}",
    delta=f"{eval_qaoa['activos_migrados']} de {len(scored_df)} activos blindados",
)
c4.metric(
    "Dependencias Criptográficas Rotas",
    f"{eval_qaoa['dependencias_rotas']}",
    delta=f"{eval_qaoa['dependencias_rotas'] - eval_trad['dependencias_rotas']} vs. Tradicional",
    delta_color="inverse",
)

roadmap_df = scored_df[["ID", "Activo Crítico", "Sector", "Cifrado Actual", "Estándar NIST PQC", "Coste Migración (k€)", "Riesgo Expuesto (k€)"]].copy()
roadmap_df["Plan Tradicional"] = ["Migrar" if x == 1 else "Posponer" for x in res["sel_trad"]]
roadmap_df["Plan Óptimo QAOA"] = ["✅ MIGRAR AHORA" if x == 1 else "⏳ Fase 2" for x in res["sel_qaoa"]]

st.subheader("3. Hoja de Ruta Priorizada de Migración NIST PQC")
st.dataframe(roadmap_df, use_container_width=True, hide_index=True)

col_g1, col_g2 = st.columns(2)

with col_g1:
    fig_bar = go.Figure(data=[
        go.Bar(name="Tradicional (Menor Coste)", x=["Riesgo Mitigado (k)", "Riesgo Residual (k)"], y=[eval_trad["riesgo_mitigado_keur"], eval_trad["riesgo_residual_keur"]], marker_color="#94a3b8"),
        go.Bar(name="Solver Clásico MILP", x=["Riesgo Mitigado (k)", "Riesgo Residual (k)"], y=[eval_milp["riesgo_mitigado_keur"], eval_milp["riesgo_residual_keur"]], marker_color="#0ea5e9"),
        go.Bar(name="IBM Qiskit QAOA", x=["Riesgo Mitigado (k)", "Riesgo Residual (k)"], y=[eval_qaoa["riesgo_mitigado_keur"], eval_qaoa["riesgo_residual_keur"]], marker_color="#10b981"),
    ])
    fig_bar.update_layout(title="Comparativa de Mitigación de Riesgo Q-Day", barmode="group", height=380)
    st.plotly_chart(fig_bar, use_container_width=True)

with col_g2:
    fig_mc = go.Figure()
    fig_mc.add_trace(go.Histogram(x=res["mc_trad"], name="Pérdida Esperada (Tradicional)", opacity=0.65, marker_color="#ef4444"))
    fig_mc.add_trace(go.Histogram(x=res["mc_qaoa"], name="Pérdida Esperada (QAOA)", opacity=0.75, marker_color="#10b981"))
    p50_qaoa = float(np.percentile(res["mc_qaoa"], 50))
    p95_qaoa = float(np.percentile(res["mc_qaoa"], 95))
    fig_mc.update_layout(
        title=f"Monte Carlo Q-Day (1.000 escenarios) | P50 QAOA: {p50_qaoa:,.1f}k{sym} · P95: {p95_qaoa:,.1f}k{sym}",
        barmode="overlay",
        xaxis_title=f"Pérdida Financiera Residual Estimada (miles {sym})",
        height=380,
    )
    st.plotly_chart(fig_mc, use_container_width=True)
