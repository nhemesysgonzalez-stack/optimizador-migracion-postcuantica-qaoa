import numpy as np
from src.pqc_engine import (
    get_default_cbom,
    compute_asset_risk_scores,
    solve_traditional_greedy,
    solve_classical_milp,
    solve_quantum_qaoa,
    evaluate_portfolio,
)

def test_risk_scoring_positive():
    df = compute_asset_risk_scores(get_default_cbom(), regulatory_multiplier=1.35, ai_acceleration_factor=1.20)
    assert (df["Riesgo Expuesto (k€)"] > 0).all()

def test_budget_and_latency_constraints_respected():
    df = compute_asset_risk_scores(get_default_cbom())
    budget = 135.0
    max_lat = 11.5
    for solver in [solve_traditional_greedy, solve_classical_milp, solve_quantum_qaoa]:
        sel = solver(df, budget, max_lat)
        spent = float(np.dot(sel, df["Coste Migración (k€)"].values))
        lat_used = float(np.dot(sel, df["Latencia PQC (+ms)"].values))
        assert spent <= budget + 1e-6
        assert lat_used <= max_lat + 1e-6

def test_qaoa_beats_traditional_baseline():
    df = compute_asset_risk_scores(get_default_cbom(), regulatory_multiplier=1.35, ai_acceleration_factor=1.20)
    budget = 135.0
    max_lat = 11.5
    eval_trad = evaluate_portfolio(df, solve_traditional_greedy(df, budget, max_lat))
    eval_qaoa = evaluate_portfolio(df, solve_quantum_qaoa(df, budget, max_lat, seed=42))
    assert eval_qaoa["riesgo_mitigado_keur"] >= eval_trad["riesgo_mitigado_keur"]
    assert eval_qaoa["dependencias_rotas"] == 0
