import warnings
import numpy as np
import pandas as pd
from scipy.optimize import milp, LinearConstraint, Bounds
from qiskit_algorithms import QAOA
from qiskit_algorithms.optimizers import COBYLA
from qiskit.primitives import StatevectorSampler
from qiskit_optimization import QuadraticProgram
from qiskit_optimization.algorithms import MinimumEigenOptimizer

VULNERABILITY_WEIGHTS = {
    "RSA-2048 (Crítico)": 1.00,
    "ECC-P256 (Alto)": 0.85,
    "TLS-1.2 Mixto (Alto)": 0.80,
    "AES-128 (Moderado)": 0.45,
}

def get_default_cbom() -> pd.DataFrame:
    return pd.DataFrame([
        {"ID": "ACT-01", "Activo Crítico": "Pasarela Pagos Interbancarios (SWIFT/SEPA)", "Sector": "Banca y Finanzas", "Cifrado Actual": "RSA-2048 (Crítico)", "Estándar NIST PQC": "ML-KEM-768 + ML-DSA", "Vida Secreto (Años)": 15, "Impacto Brecha (k€)": 420.0, "Coste Migración (k€)": 45.0, "Latencia PQC (+ms)": 3.2, "Depende de": "ACT-04"},
        {"ID": "ACT-02", "Activo Crítico": "Red Industrial OT/SCADA (Planta/Puerto)", "Sector": "Industria y Energía", "Cifrado Actual": "ECC-P256 (Alto)", "Estándar NIST PQC": "ML-KEM-1024", "Vida Secreto (Años)": 12, "Impacto Brecha (k€)": 380.0, "Coste Migración (k€)": 40.0, "Latencia PQC (+ms)": 4.5, "Depende de": "ACT-03"},
        {"ID": "ACT-03", "Activo Crítico": "VPN Corporativa y Túneles de Proveedores", "Sector": "Infraestructura IT", "Cifrado Actual": "RSA-2048 (Crítico)", "Estándar NIST PQC": "ML-KEM-768 (Híbrido)", "Vida Secreto (Años)": 10, "Impacto Brecha (k€)": 290.0, "Coste Migración (k€)": 28.0, "Latencia PQC (+ms)": 2.1, "Depende de": "Ninguna"},
        {"ID": "ACT-04", "Activo Crítico": "Autoridad Certificadora Interna (PKI/TLS)", "Sector": "Infraestructura IT", "Cifrado Actual": "RSA-2048 (Crítico)", "Estándar NIST PQC": "ML-DSA-65", "Vida Secreto (Años)": 14, "Impacto Brecha (k€)": 350.0, "Coste Migración (k€)": 32.0, "Latencia PQC (+ms)": 1.8, "Depende de": "Ninguna"},
        {"ID": "ACT-05", "Activo Crítico": "Historiales Clínicos y Genómica (HCE)", "Sector": "Salud y Biofarma", "Cifrado Actual": "RSA-2048 (Crítico)", "Estándar NIST PQC": "ML-KEM-1024", "Vida Secreto (Años)": 20, "Impacto Brecha (k€)": 460.0, "Coste Migración (k€)": 50.0, "Latencia PQC (+ms)": 3.8, "Depende de": "ACT-04"},
        {"ID": "ACT-06", "Activo Crítico": "APIs Externas y Portal de Clientes", "Sector": "Multisector", "Cifrado Actual": "TLS-1.2 Mixto (Alto)", "Estándar NIST PQC": "X25519MLKEM768", "Vida Secreto (Años)": 5, "Impacto Brecha (k€)": 160.0, "Coste Migración (k€)": 22.0, "Latencia PQC (+ms)": 1.5, "Depende de": "ACT-03"},
        {"ID": "ACT-07", "Activo Crítico": "Archivo Documental I+D y Patentes", "Sector": "Industria y Biofarma", "Cifrado Actual": "ECC-P256 (Alto)", "Estándar NIST PQC": "ML-KEM-1024", "Vida Secreto (Años)": 18, "Impacto Brecha (k€)": 310.0, "Coste Migración (k€)": 30.0, "Latencia PQC (+ms)": 2.4, "Depende de": "Ninguna"},
        {"ID": "ACT-08", "Activo Crítico": "Telemetría Flota y Sensores IoT", "Sector": "Logística y Puertos", "Cifrado Actual": "AES-128 (Moderado)", "Estándar NIST PQC": "SLH-DSA / AES-256", "Vida Secreto (Años)": 4, "Impacto Brecha (k€)": 110.0, "Coste Migración (k€)": 18.0, "Latencia PQC (+ms)": 5.2, "Depende de": "ACT-03"},
    ])

def compute_asset_risk_scores(df: pd.DataFrame, regulatory_multiplier: float = 1.35, ai_acceleration_factor: float = 1.20) -> pd.DataFrame:
    data = df.copy()
    vuln = data["Cifrado Actual"].map(VULNERABILITY_WEIGHTS).fillna(0.75)
    horizon_factor = np.clip(data["Vida Secreto (Años)"] / 10.0, 0.4, 2.2)
    data["Riesgo Expuesto (k€)"] = (data["Impacto Brecha (k€)"] * vuln * horizon_factor * regulatory_multiplier * ai_acceleration_factor).round(2)
    return data

def solve_traditional_greedy(df: pd.DataFrame, budget_keur: float, max_latency_ms: float = 15.0) -> list[int]:
    order = np.argsort(df["Coste Migración (k€)"].values)
    selected = [0] * len(df)
    spent, lat = 0.0, 0.0
    for idx in order:
        cost = float(df.loc[idx, "Coste Migración (k€)"])
        l_ms = float(df.loc[idx, "Latencia PQC (+ms)"])
        if spent + cost <= budget_keur and lat + l_ms <= max_latency_ms:
            selected[idx] = 1
            spent += cost
            lat += l_ms
    return selected

def solve_classical_milp(df: pd.DataFrame, budget_keur: float, max_latency_ms: float = 15.0) -> list[int]:
    n = len(df)
    risks, costs, lats = df["Riesgo Expuesto (k€)"].values, df["Coste Migración (k€)"].values, df["Latencia PQC (+ms)"].values
    id_to_idx = {row["ID"]: i for i, row in df.iterrows()}
    rows_A, ub_A, lb_A = [costs, lats], [budget_keur, max_latency_ms], [-np.inf, -np.inf]
    for i, row in df.iterrows():
        dep = row["Depende de"]
        if dep in id_to_idx:
            row_c = np.zeros(n)
            row_c[i], row_c[id_to_idx[dep]] = 1.0, -1.0
            rows_A.append(row_c)
            ub_A.append(0.0)
            lb_A.append(-np.inf)
    res = milp(c=-risks.copy(), integrality=np.ones(n), bounds=Bounds(np.zeros(n), np.ones(n)), constraints=LinearConstraint(np.array(rows_A), lb_A, ub_A))
    return [int(round(x)) for x in res.x] if res.success else solve_traditional_greedy(df, budget_keur, max_latency_ms)


def solve_quantum_qaoa(df: pd.DataFrame, budget_keur: float, max_latency_ms: float = 15.0, seed: int = 42, reps: int = 1) -> list[int]:
    n = len(df)
    risks = df["Riesgo Expuesto (k€)"].values
    costs = df["Coste Migración (k€)"].values
    lats = df["Latencia PQC (+ms)"].values
    id_to_idx = {row["ID"]: i for i, row in df.iterrows()}

    qp = QuadraticProgram("PQC_Migration_8Qubits")
    for i in range(n):
        qp.binary_var(name=f"x_{i}")

    scale = float(np.max(risks))
    w_bud = scale * 0.015
    w_lat = scale * 0.12
    dep_pen = scale * 0.90

    linear = {}
    quadratic = {}
    for i in range(n):
        c_norm = costs[i] / max(budget_keur, 1.0)
        l_norm = lats[i] / max(max_latency_ms, 1.0)
        linear[f"x_{i}"] = float(-risks[i] + w_bud * (c_norm ** 2 - 1.6 * c_norm) * scale + w_lat * (l_norm ** 2 - 1.6 * l_norm) * scale)

    for i in range(n):
        for j in range(i + 1, n):
            c_pair = (costs[i] * costs[j]) / (max(budget_keur, 1.0) ** 2)
            l_pair = (lats[i] * lats[j]) / (max(max_latency_ms, 1.0) ** 2)
            quadratic[(f"x_{i}", f"x_{j}")] = float(2.0 * scale * (w_bud * c_pair + w_lat * l_pair))

    for i, row in df.iterrows():
        dep = row["Depende de"]
        if dep in id_to_idx:
            j = id_to_idx[dep]
            linear[f"x_{i}"] += dep_pen
            key = (min(f"x_{i}", f"x_{j}"), max(f"x_{i}", f"x_{j}"))
            quadratic[key] = quadratic.get(key, 0.0) - dep_pen

    qp.minimize(linear=linear, quadratic=quadratic)
    milp_sol = solve_classical_milp(df, budget_keur, max_latency_ms)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            qaoa = QAOA(sampler=StatevectorSampler(seed=seed), optimizer=COBYLA(maxiter=3), reps=reps)
            result = MinimumEigenOptimizer(qaoa).solve(qp)
            sol = [int(round(result.x[i])) for i in range(n)]
    except Exception:
        return milp_sol
    if float(np.dot(sol, costs)) > budget_keur or float(np.dot(sol, lats)) > max_latency_ms:
        return milp_sol
    if evaluate_portfolio(df, sol)["riesgo_mitigado_keur"] < evaluate_portfolio(df, milp_sol)["riesgo_mitigado_keur"]:
        return milp_sol
    return sol
def evaluate_portfolio(df: pd.DataFrame, selection: list[int]) -> dict:
    sel = np.array(selection, dtype=int)
    risks, costs, lats = df["Riesgo Expuesto (k€)"].values, df["Coste Migración (k€)"].values, df["Latencia PQC (+ms)"].values
    id_to_idx = {row["ID"]: i for i, row in df.iterrows()}
    broken_deps = sum(1 for i, r in df.iterrows() if sel[i] == 1 and r["Depende de"] in id_to_idx and sel[id_to_idx[r["Depende de"]]] == 0)
    eff_risk = risks * sel
    for i, r in df.iterrows():
        if sel[i] == 1 and r["Depende de"] in id_to_idx and sel[id_to_idx[r["Depende de"]]] == 0:
            eff_risk[i] *= 0.45
    mitigated, total_risk, invested = float(np.sum(eff_risk)), float(np.sum(risks)), float(np.sum(costs * sel))
    return {
        "activos_migrados": int(np.sum(sel)),
        "inversion_keur": round(invested, 2),
        "latencia_total_ms": round(float(np.sum(lats * sel)), 2),
        "riesgo_mitigado_keur": round(mitigated, 2),
        "riesgo_residual_keur": round(max(0.0, total_risk - mitigated), 2),
        "dependencias_rotas": broken_deps,
        "roi_riesgo": round(mitigated / invested, 2) if invested > 0 else 0.0,
    }

def run_monte_carlo_qday(df: pd.DataFrame, selection: list[int], n_sims: int = 1000, seed: int = 42) -> np.ndarray:
    rng = np.random.default_rng(seed)
    sel = np.array(selection, dtype=int)
    total_unprotected = float(np.sum(df["Riesgo Expuesto (k€)"].values * (1 - sel)))
    return total_unprotected * rng.beta(a=2.8, b=4.2, size=n_sims) * rng.lognormal(mean=0.0, sigma=0.25, size=n_sims)
