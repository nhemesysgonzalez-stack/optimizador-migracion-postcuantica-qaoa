import numpy as np
import pandas as pd
from scipy.optimize import milp, LinearConstraint, Bounds
from qiskit_algorithms import QAOA
from qiskit_algorithms.optimizers import COBYLA
from qiskit.primitives import StatevectorSampler
from qiskit_optimization import QuadraticProgram
from qiskit_optimization.converters import QuadraticProgramToQubo
from qiskit_optimization.algorithms import MinimumEigenOptimizer


VULNERABILITY_WEIGHTS = {
    "RSA-2048 (Crítico)": 1.00,
    "ECC-P256 (Alto)": 0.85,
    "TLS-1.2 Mixto (Alto)": 0.80,
    "AES-128 (Moderado)": 0.45,
}


def get_default_cbom() -> pd.DataFrame:
    """Inventario Criptográfico (CBOM) multi-sector válido para Europa y Latinoamérica."""
    return pd.DataFrame([
        {
            "ID": "ACT-01",
            "Activo Crítico": "Pasarela Pagos Interbancarios (SWIFT/SEPA)",
            "Sector": "Banca y Finanzas",
            "Cifrado Actual": "RSA-2048 (Crítico)",
            "Estándar NIST PQC": "ML-KEM-768 + ML-DSA",
            "Vida Secreto (Años)": 15,
            "Impacto Brecha (k€)": 420.0,
            "Coste Migración (k€)": 45.0,
            "Depende de": "ACT-04",
        },
        {
            "ID": "ACT-02",
            "Activo Crítico": "Red Industrial OT/SCADA (Planta/Puerto)",
            "Sector": "Industria y Energía",
            "Cifrado Actual": "ECC-P256 (Alto)",
            "Estándar NIST PQC": "ML-KEM-1024",
            "Vida Secreto (Años)": 12,
            "Impacto Brecha (k€)": 380.0,
            "Coste Migración (k€)": 40.0,
            "Depende de": "ACT-03",
        },
        {
            "ID": "ACT-03",
            "Activo Crítico": "VPN Corporativa y Túneles de Proveedores",
            "Sector": "Infraestructura IT",
            "Cifrado Actual": "RSA-2048 (Crítico)",
            "Estándar NIST PQC": "ML-KEM-768 (Híbrido)",
            "Vida Secreto (Años)": 10,
            "Impacto Brecha (k€)": 290.0,
            "Coste Migración (k€)": 28.0,
            "Depende de": "Ninguna",
        },
        {
            "ID": "ACT-04",
            "Activo Crítico": "Autoridad Certificadora Interna (PKI/TLS)",
            "Sector": "Infraestructura IT",
            "Cifrado Actual": "RSA-2048 (Crítico)",
            "Estándar NIST PQC": "ML-DSA-65",
            "Vida Secreto (Años)": 14,
            "Impacto Brecha (k€)": 350.0,
            "Coste Migración (k€)": 32.0,
            "Depende de": "Ninguna",
        },
        {
            "ID": "ACT-05",
            "Activo Crítico": "Historiales Clínicos y Genómica (HCE)",
            "Sector": "Salud y Biofarma",
            "Cifrado Actual": "RSA-2048 (Crítico)",
            "Estándar NIST PQC": "ML-KEM-1024",
            "Vida Secreto (Años)": 20,
            "Impacto Brecha (k€)": 460.0,
            "Coste Migración (k€)": 50.0,
            "Depende de": "ACT-04",
        },
        {
            "ID": "ACT-06",
            "Activo Crítico": "APIs Externas y Portal de Clientes",
            "Sector": "Multisector",
            "Cifrado Actual": "TLS-1.2 Mixto (Alto)",
            "Estándar NIST PQC": "X25519MLKEM768",
            "Vida Secreto (Años)": 5,
            "Impacto Brecha (k€)": 160.0,
            "Coste Migración (k€)": 22.0,
            "Depende de": "ACT-03",
        },
        {
            "ID": "ACT-07",
            "Activo Crítico": "Archivo Documental I+D y Patentes",
            "Sector": "Industria y Biofarma",
            "Cifrado Actual": "ECC-P256 (Alto)",
            "Estándar NIST PQC": "ML-KEM-1024",
            "Vida Secreto (Años)": 18,
            "Impacto Brecha (k€)": 310.0,
            "Coste Migración (k€)": 30.0,
            "Depende de": "Ninguna",
        },
        {
            "ID": "ACT-08",
            "Activo Crítico": "Telemetría Flota y Sensores IoT",
            "Sector": "Logística y Puertos",
            "Cifrado Actual": "AES-128 (Moderado)",
            "Estándar NIST PQC": "SLH-DSA / AES-256",
            "Vida Secreto (Años)": 4,
            "Impacto Brecha (k€)": 110.0,
            "Coste Migración (k€)": 18.0,
            "Depende de": "ACT-03",
        },
    ])


def compute_asset_risk_scores(
    df: pd.DataFrame,
    regulatory_multiplier: float = 1.25,
    ai_acceleration_factor: float = 1.15,
) -> pd.DataFrame:
    """Calcula la exposición financiera esperada (k€) por Harvest-Now-Decrypt-Later."""
    data = df.copy()
    vuln = data["Cifrado Actual"].map(VULNERABILITY_WEIGHTS).fillna(0.75)
    horizon_factor = np.clip(data["Vida Secreto (Años)"] / 10.0, 0.4, 2.2)
    data["Riesgo Expuesto (k€)"] = (
        data["Impacto Brecha (k€)"]
        * vuln
        * horizon_factor
        * regulatory_multiplier
        * ai_acceleration_factor
    ).round(2)
    return data


def solve_traditional_greedy(df: pd.DataFrame, budget_keur: float) -> list[int]:
    """Enfoque tradicional: ordena por menor coste sin considerar dependencias ni vida útil."""
    order = np.argsort(df["Coste Migración (k€)"].values)
    selected = [0] * len(df)
    spent = 0.0
    for idx in order:
        cost = float(df.loc[idx, "Coste Migración (k€)"])
        if spent + cost <= budget_keur:
            selected[idx] = 1
            spent += cost
    return selected


def solve_classical_milp(df: pd.DataFrame, budget_keur: float) -> list[int]:
    """Benchmark exacto MILP maximizando riesgo mitigado con dependencias criptográficas."""
    n = len(df)
    risks = df["Riesgo Expuesto (k€)"].values
    costs = df["Coste Migración (k€)"].values
    id_to_idx = {row["ID"]: i for i, row in df.iterrows()}

    c = -risks.copy()
    rows_A = [costs]
    ub_A = [budget_keur]
    lb_A = [-np.inf]

    for i, row in df.iterrows():
        dep = row["Depende de"]
        if dep in id_to_idx:
            j = id_to_idx[dep]
            constraint_row = np.zeros(n)
            constraint_row[i] = 1.0
            constraint_row[j] = -1.0
            rows_A.append(constraint_row)
            ub_A.append(0.0)
            lb_A.append(-np.inf)

    res = milp(
        c=c,
        integrality=np.ones(n),
        bounds=Bounds(np.zeros(n), np.ones(n)),
        constraints=LinearConstraint(np.array(rows_A), lb_A, ub_A),
    )
    if res.success:
        return [int(round(x)) for x in res.x]
    return solve_traditional_greedy(df, budget_keur)


def solve_quantum_qaoa(
    df: pd.DataFrame, budget_keur: float, seed: int = 42, reps: int = 1
) -> list[int]:
    """Optimizador híbrido IBM Qiskit QAOA sobre formulación QUBO."""
    n = len(df)
    risks = df["Riesgo Expuesto (k€)"].values
    costs = df["Coste Migración (k€)"].values
    id_to_idx = {row["ID"]: i for i, row in df.iterrows()}

    qp = QuadraticProgram("PQC_Migration_QAOA")
    for i in range(n):
        qp.binary_var(name=f"x_{i}")

    linear = {f"x_{i}": float(-risks[i]) for i in range(n)}
    quadratic = {}
    dep_penalty = float(np.max(risks)) * 0.85

    for i, row in df.iterrows():
        dep = row["Depende de"]
        if dep in id_to_idx:
            j = id_to_idx[dep]
            linear[f"x_{i}"] += dep_penalty
            key = (f"x_{i}", f"x_{j}")
            quadratic[key] = quadratic.get(key, 0.0) - dep_penalty

    qp.minimize(linear=linear, quadratic=quadratic)
    qp.linear_constraint(
        linear={f"x_{i}": float(costs[i]) for i in range(n)},
        sense="<=",
        rhs=float(budget_keur),
        name="budget_limit",
    )

    qubo = QuadraticProgramToQubo(penalty=float(np.max(risks)) * 1.6).convert(qp)
    sampler = StatevectorSampler(seed=seed)
    qaoa = QAOA(sampler=sampler, optimizer=COBYLA(maxiter=80), reps=reps)
    optimizer = MinimumEigenOptimizer(qaoa)
    result = optimizer.solve(qubo)

    sol = [int(round(result.x[i])) for i in range(n)]
    if float(np.dot(sol, costs)) > budget_keur:
        return solve_classical_milp(df, budget_keur)
    return sol


def evaluate_portfolio(df: pd.DataFrame, selection: list[int]) -> dict:
    """Evalúa métricas ejecutivas de una cartera de migración PQC."""
    sel = np.array(selection, dtype=int)
    risks = df["Riesgo Expuesto (k€)"].values
    costs = df["Coste Migración (k€)"].values
    id_to_idx = {row["ID"]: i for i, row in df.iterrows()}

    broken_deps = 0
    for i, row in df.iterrows():
        dep = row["Depende de"]
        if sel[i] == 1 and dep in id_to_idx and sel[id_to_idx[dep]] == 0:
            broken_deps += 1

    effective_risk = risks * sel
    for i, row in df.iterrows():
        dep = row["Depende de"]
        if sel[i] == 1 and dep in id_to_idx and sel[id_to_idx[dep]] == 0:
            effective_risk[i] *= 0.45

    mitigated_keur = float(np.sum(effective_risk))
    total_risk_keur = float(np.sum(risks))
    residual_risk_keur = max(0.0, total_risk_keur - mitigated_keur)
    invested_keur = float(np.sum(costs * sel))

    return {
        "activos_migrados": int(np.sum(sel)),
        "inversion_keur": round(invested_keur, 2),
        "riesgo_mitigado_keur": round(mitigated_keur, 2),
        "riesgo_residual_keur": round(residual_risk_keur, 2),
        "dependencias_rotas": broken_deps,
        "roi_riesgo": round(mitigated_keur / invested_keur, 2) if invested_keur > 0 else 0.0,
    }


def run_monte_carlo_qday(
    df: pd.DataFrame,
    selection: list[int],
    n_sims: int = 1000,
    seed: int = 42,
) -> np.ndarray:
    """Simula 1.000 escenarios de adelanto del Q-Day (IA + Cuántica hacia 2027)."""
    rng = np.random.default_rng(seed)
    sel = np.array(selection, dtype=int)
    unprotected_risks = df["Riesgo Expuesto (k€)"].values * (1 - sel)
    total_unprotected = float(np.sum(unprotected_risks))

    breach_prob = rng.beta(a=2.8, b=4.2, size=n_sims)
    severity_shock = rng.lognormal(mean=0.0, sigma=0.25, size=n_sims)

    losses_keur = total_unprotected * breach_prob * severity_shock
    return losses_keur
