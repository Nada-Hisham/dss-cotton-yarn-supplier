"""
decision_analysis.py
Decision Analysis under uncertainty and risk:
Maximax, Maximin, Hurwicz, Laplace, Minimax Regret, EMV.
"""
import numpy as np
import pandas as pd


def solve_decision_analysis(payoff_df, probabilities, alpha=0.6):
    """
    payoff_df     : DataFrame, rows = alternatives, columns = states of nature
                    (profits: higher is better).
    probabilities : list/array, one probability per column (must sum to 1).
    alpha         : Hurwicz coefficient of optimism (0..1).

    Returns (summary_df, regret_df, winners).
    """
    probs = np.asarray(probabilities, dtype=float)

    # ---- validation ----
    if payoff_df.shape[0] < 1 or payoff_df.shape[1] < 1:
        raise ValueError("payoff_df must not be empty.")
    if len(probs) != payoff_df.shape[1]:
        raise ValueError("Number of probabilities must equal number of states (columns).")
    if np.any(probs < 0) or not np.isclose(probs.sum(), 1.0, atol=1e-6):
        raise ValueError("Probabilities must be non-negative and sum to 1.")
    if not 0 <= alpha <= 1:
        raise ValueError("alpha must be between 0 and 1.")

    payoff = payoff_df.astype(float)

    # ---- the six rules (each row-wise) ----
    maximax = payoff.max(axis=1)
    maximin = payoff.min(axis=1)
    hurwicz = alpha * maximax + (1 - alpha) * maximin
    laplace = payoff.mean(axis=1)
    emv = payoff.mul(probs, axis=1).sum(axis=1)

    # ---- regret table: built column by column, then read row by row ----
    regret_df = payoff.max(axis=0) - payoff          # best in column minus each payoff
    max_regret = regret_df.max(axis=1)
    regret_out = regret_df.copy()
    regret_out["Max Regret"] = max_regret

    # ---- summary ----
    summary_df = pd.DataFrame({
        "Maximax": maximax,
        "Maximin": maximin,
        f"Hurwicz (a={alpha})": hurwicz,
        "Laplace": laplace.round(2),
        "Max Regret": max_regret,
        "EMV": emv,
    })
    summary_df.index.name = "Alternative"

    # ---- winners ----
    winners = {
        "Maximax": maximax.idxmax(),
        "Maximin": maximin.idxmax(),
        "Hurwicz": hurwicz.idxmax(),
        "Laplace": laplace.idxmax(),
        "Minimax Regret": max_regret.idxmin(),   # smallest maximum regret wins
        "EMV": emv.idxmax(),
    }
    return summary_df, regret_out, winners


if __name__ == "__main__":
    payoff = pd.DataFrame(
        {"High": [200, 150, 180, 190],
         "Moderate": [110, 130, 120, 150],
         "Low": [-20, 110, 40, 90]},
        index=["S1 Nile Delta Yarns", "S2 Alexandria Spinning Co.",
               "S3 Delta Cotton Traders", "S4 Cairo Fibers"],
    )
    summary, regret, winners = solve_decision_analysis(payoff, [0.5, 0.3, 0.2], 0.6)
    print(summary, "\n")
    print(regret, "\n")
    print(winners)