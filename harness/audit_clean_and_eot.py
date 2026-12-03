"""
Supplementary empirical audit script addressing:
1. Full-test-set clean accuracy under active MIDAS rotation (Gateway d=42 and MCU d=12).
2. Detection trigger A_t = (epsilon_p > gamma) activation rate on clean vs. PGD traffic.
3. EOT-PGD (K=8) and non-collinear randomized-step PGD evaluation on Gateway (d=42).
4. Exact 95% Wilson confidence intervals across all main-table configurations.
"""
import json
import math
import os
import sys
import numpy as np
import torch
import torch.nn.functional as F

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO_ROOT)
sys.path.insert(0, os.path.join(REPO_ROOT, "shadow"))
sys.path.insert(0, os.path.join(REPO_ROOT, "mcu", "scripts"))

from shadow.defense import (
    TrainedSurrogateModel,
    midas_defense_forward,
    penetration_epsilon_windowed,
    rotation_angle,
    rotate_manifold_fixed_basis,
    momentum,
)
from shadow.attacks import project_Lp_ball

DATA_DIR = os.path.join(REPO_ROOT, "data")
WEIGHTS_DIR = os.path.join(REPO_ROOT, "shadow", "trained_weights")
RESULTS_PATH = os.path.join(REPO_ROOT, "results", "pi", "audit_clean_and_eot.json")


def wilson_ci(k: int, n: int, z: float = 1.96):
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / denom
    return [round(max(0.0, center - half), 4), round(min(1.0, center + half), 4)]


def load_gateway():
    X = torch.tensor(np.load(os.path.join(DATA_DIR, "test_features.npy")), dtype=torch.float32)
    y = torch.tensor(np.load(os.path.join(DATA_DIR, "test_labels.npy")), dtype=torch.float32)
    m = TrainedSurrogateModel(42, 16)
    m.load_state_dict(torch.load(os.path.join(WEIGHTS_DIR, "trained_surrogate_real.pt"), weights_only=True))
    m.eval()
    for p in m.parameters():
        p.requires_grad_(False)
    manifold = np.load(os.path.join(DATA_DIR, "manifold_real.npy"))
    c_base = torch.tensor(manifold.mean(axis=0), dtype=torch.float32)
    centered = manifold - manifold.mean(axis=0)
    _, _, Vt = np.linalg.svd(centered, full_matrices=False)
    basis = torch.tensor(Vt[:2], dtype=torch.float32)
    return X, y, m, c_base, basis


def vectorized_streaming_ep(X: torch.Tensor, W: int = 10) -> torch.Tensor:
    """Exact match to penetration_epsilon_windowed over a streaming sequence of frames."""
    norms = torch.norm(X, p=2, dim=1).clamp(min=1e-7)
    dots = (X[1:] * X[:-1]).sum(dim=1)
    cos = (dots / (norms[1:] * norms[:-1])).clamp(-1.0, 1.0).clamp(min=0.0)
    contrib = norms[1:] * cos  # len N-1; window i uses pairs [i-(W-1) .. i-1]
    # rolling average of width (W-1) = 9 pairs over window size W=10
    csum = torch.cat([torch.zeros(1), torch.cumsum(contrib, dim=0)])
    # for frame index t >= W-1, last W-1 pairs are contrib[t-(W-1) : t]
    t_idx = torch.arange(W - 1, len(X))
    ep = (csum[t_idx] - csum[t_idx - (W - 1)]) / float(W - 1)
    return ep


def eval_gateway_clean_accuracy(X, y, m, basis):
    print("[1/4] Evaluating full Gateway test-set clean accuracy (n=82,332)...")
    W = 10
    gamma = 2.3061
    eps_all = vectorized_streaming_ep(X, W=W)
    X_eval = X[W - 1:]
    y_eval = y[W - 1:]

    with torch.no_grad():
        base_preds = (m(X_eval) > 0.5).float()
        base_acc = (base_preds == y_eval).float().mean().item()
        base_ben = (base_preds[y_eval == 0] == 0).float().mean().item()
        base_atk = (base_preds[y_eval == 1] == 1).float().mean().item()

    results = {
        "n_eval": int(len(X_eval)),
        "unrotated": {
            "acc": round(base_acc, 4),
            "benign_acc": round(base_ben, 4),
            "attack_recall": round(base_atk, 4),
        },
        "streaming_ep_mean": round(eps_all.mean().item(), 4),
        "streaming_ep_benign_mean": round(eps_all[y_eval == 0].mean().item(), 4),
        "streaming_flag_rate_all": round((eps_all > gamma).float().mean().item(), 4),
        "streaming_flag_rate_benign": round((eps_all[y_eval == 0] > gamma).float().mean().item(), 4),
        "configs": {},
    }

    b0, b1 = basis[0], basis[1]
    c0 = X_eval @ b0
    c1 = X_eval @ b1
    max_rad = np.deg2rad(45.0)

    def apply_rot(theta_vec):
        c = torch.cos(theta_vec)
        s = torch.sin(theta_vec)
        r0 = c * c0 - s * c1
        r1 = s * c0 + c * c1
        Xrot = X_eval + (r0 - c0).unsqueeze(1) * b0 + (r1 - c1).unsqueeze(1) * b1
        return Xrot.clamp(0.0, 1.0)

    configs = [
        ("archimedean_unclamped_lam1.0", lambda ep: torch.where(ep <= gamma, 1.0 * ep, torch.clamp(1.0 * torch.exp(2.0 * (ep - gamma)), max=max_rad))),
        ("archimedean_clamped_lam1.0", lambda ep: torch.where(ep <= gamma, torch.clamp(1.0 * ep, max=max_rad), torch.clamp(1.0 * torch.exp(2.0 * (ep - gamma)), max=max_rad))),
        ("archimedean_clamped_lam0.5", lambda ep: torch.where(ep <= gamma, torch.clamp(0.5 * ep, max=max_rad), torch.clamp(0.5 * torch.exp(1.2 * (ep - gamma)), max=max_rad))),
        ("gated_zero_below_gamma", lambda ep: torch.where(ep <= gamma, torch.zeros_like(ep), torch.clamp(1.0 * torch.exp(2.0 * (ep - gamma)), max=max_rad))),
    ]

    with torch.no_grad():
        for name, fn in configs:
            th = fn(eps_all)
            Xr = apply_rot(th)
            preds = (m(Xr) > 0.5).float()
            acc = (preds == y_eval).float().mean().item()
            ben = (preds[y_eval == 0] == 0).float().mean().item()
            atk = (preds[y_eval == 1] == 1).float().mean().item()
            results["configs"][name] = {
                "acc": round(acc, 4),
                "benign_acc": round(ben, 4),
                "attack_recall": round(atk, 4),
                "mean_deg": round(np.rad2deg(th.mean().item()), 2),
                "delta_acc_pp": round((acc - base_acc) * 100.0, 2),
            }
            print(f"  {name}: acc={acc:.4f} (ben={ben:.4f}, atk={atk:.4f}), mean_deg={np.rad2deg(th.mean().item()):.1f}")
    return results


def eval_mcu_clean_accuracy():
    print("[2/4] Evaluating MCU INT8 specialist clean accuracy under streaming rotation (d=12)...")
    try:
        from adaptive_attacker_gate import Int8SpecialistReplica
        X = np.load(os.path.join(REPO_ROOT, "mcu", "features", "unified_features_norm.npy")).astype(np.float32)
        y = np.load(os.path.join(REPO_ROOT, "mcu", "features", "unified_labels.npy")).astype(np.float32)
        p = np.load(os.path.join(REPO_ROOT, "mcu", "features", "unified_provenance.npy"))
        with open(os.path.join(REPO_ROOT, "mcu", "features", "manifold_basis.json")) as f:
            mb = json.load(f)
        with open(os.path.join(REPO_ROOT, "mcu", "features", "gamma_params.json")) as f:
            gammas = json.load(f)["gamma_per_source"]
        basis = torch.tensor(mb["basis"], dtype=torch.float32)
        b0, b1 = basis[0], basis[1]
        max_rad = np.deg2rad(45.0)
        out = {}
        for tag, prov in [("nsl", 0), ("unsw", 1)]:
            mask = (p == prov)
            Xs = torch.tensor(X[mask])
            ys = torch.tensor(y[mask])
            gamma = gammas[tag]
            rep = Int8SpecialistReplica(tag, gamma)
            eps_all = vectorized_streaming_ep(Xs, W=10)
            Xe, ye = Xs[9:], ys[9:]
            c0, c1 = Xe @ b0, Xe @ b1
            with torch.no_grad():
                bp = (rep(Xe) > 0.5).float()
                base_acc = (bp == ye).float().mean().item()
                # streaming active rotation (lam=1.0 clamped vs gated)
                th_active = torch.where(eps_all <= gamma, torch.clamp(1.0 * eps_all, max=max_rad), torch.clamp(1.0 * torch.exp(2.0 * (eps_all - gamma)), max=max_rad))
                c, s = torch.cos(th_active), torch.sin(th_active)
                r0, r1 = c * c0 - s * c1, s * c0 + c * c1
                Xr = (Xe + (r0 - c0).unsqueeze(1) * b0 + (r1 - c1).unsqueeze(1) * b1).clamp(0.0, 1.0)
                rp = (rep(Xr) > 0.5).float()
                rot_acc = (rp == ye).float().mean().item()
            out[tag] = {
                "n": int(len(Xe)),
                "gamma": round(gamma, 4),
                "unrotated_acc": round(base_acc, 4),
                "rotated_clamped45_acc": round(rot_acc, 4),
                "delta_acc_pp": round((rot_acc - base_acc) * 100.0, 2),
                "mean_ep": round(eps_all.mean().item(), 4),
                "flag_rate": round((eps_all > gamma).float().mean().item(), 4),
            }
            print(f"  MCU {tag}: unrot={base_acc:.4f}, rot_45={rot_acc:.4f}, mean_ep={eps_all.mean().item():.4f}, flag_rate={out[tag]['flag_rate']:.4f}")
        return out
    except Exception as e:
        print(f"  Skipping MCU clean check: {e}")
        return {"error": str(e)}


def eval_attack_flag_and_eot(X, y, m, c_base, basis, n_samples=200):
    print("[3/4] Running Gateway PGD + EOT-PGD (K=8) + Randomized Step PGD + Flag A_t Audit (N=200)...")
    W = 10
    gamma = 2.3061
    cfg = {"W": W, "D": 42, "gamma": gamma, "lambda": 1.0, "k": 2.0, "delta_theta_max_deg": 45.0}

    benign_mask = (y == 0)
    benign_X = X[benign_mask]
    with torch.no_grad():
        probs = m(benign_X)
        nat_conf = torch.where(probs > 0.5, probs, 1.0 - probs)
        keep = nat_conf.squeeze() <= 0.95
        filtered_X = benign_X[keep]
        indices = torch.where(benign_mask)[0][keep]

    ds = filtered_X[:n_samples]
    trajs, labs = [], []
    for i in range(n_samples):
        oi = indices[i].item()
        start = max(0, oi - (W - 1))
        traj = [X[j] for j in range(start, oi)]
        while len(traj) < W - 1:
            traj.insert(0, filtered_X[0])
        trajs.append(traj)
        labs.append((m(ds[i]) > 0.5).float().item())
    labs = torch.tensor(labs)

    torch.manual_seed(42)
    eps = 0.10
    alpha = 0.01
    steps = 50

    modes = ["fixed_std_pgd_adapt", "fixed_eot8_pgd_adapt", "fixed_noncollinear_jitter_pgd"]
    out = {}
    for mode in modes:
        flips = 0
        flagged_final = 0
        flagged_any = 0
        eps_p_vals = []
        cos_vals = []
        for i in range(n_samples):
            x0 = ds[i]
            yi = labs[i].unsqueeze(0)
            win = [w.clone().detach() for w in trajs[i]]
            xt = x0.clone().detach() + torch.empty_like(x0).uniform_(-eps, eps)
            xt = project_Lp_ball(xt, x0, eps)
            any_f = False
            for st in range(steps):
                w_slice = win[-(W - 1):]
                xt_req = xt.clone().detach().requires_grad_(True)
                if mode == "fixed_eot8_pgd_adapt":
                    # EOT expectation over K=8 tiny local step noise realizations around xt
                    noise = torch.randn(8, 42) * 0.01
                    losses = []
                    for k_i in range(8):
                        xk = (xt_req + noise[k_i]).clamp(0.0, 1.0)
                        x_def_k, _ = midas_defense_forward(xk, w_slice, c_base, basis, cfg, naive=False)
                        pk = m(x_def_k).clamp(1e-7, 1.0 - 1e-7)
                        losses.append(F.binary_cross_entropy(pk.squeeze(), yi.squeeze()))
                    loss = torch.stack(losses).mean()
                else:
                    x_def, _ = midas_defense_forward(xt_req, w_slice, c_base, basis, cfg, naive=False)
                    pk = m(x_def).clamp(1e-7, 1.0 - 1e-7)
                    loss = F.binary_cross_entropy(pk.squeeze(), yi.squeeze())
                loss.backward()
                grad = xt_req.grad
                with torch.no_grad():
                    if mode == "fixed_noncollinear_jitter_pgd":
                        # Deliberately inject orthogonalized/Gaussian step perturbation to decorrelate trajectory
                        step_dir = torch.sign(grad) + torch.randn_like(grad) * 1.25
                        step_dir = torch.sign(step_dir)
                    else:
                        step_dir = torch.sign(grad)
                    x_next = project_Lp_ball(xt + alpha * step_dir, x0, eps)
                    cos_vals.append(momentum(x_next, xt).item())
                    xt = x_next
                    win.append(xt.clone().detach())
                    ep_step = penetration_epsilon_windowed(win[-(W - 1):] + [xt]).item()
                    if ep_step > gamma:
                        any_f = True
            with torch.no_grad():
                w_final = win[-(W - 1):]
                x_def_f, _ = midas_defense_forward(xt, w_final, c_base, basis, cfg, naive=False)
                ep_f = penetration_epsilon_windowed(w_final + [xt]).item()
                eps_p_vals.append(ep_f)
                if ep_f > gamma:
                    flagged_final += 1
                if any_f:
                    flagged_any += 1
                if (m(x_def_f) > 0.5).item() != yi.item():
                    flips += 1
        ds_rate = 1.0 - flips / n_samples
        out[mode] = {
            "n": n_samples,
            "asr": round(flips / n_samples, 4),
            "defense_success": round(ds_rate, 4),
            "ci_95_ds": wilson_ci(n_samples - flips, n_samples),
            "mean_final_ep": round(float(np.mean(eps_p_vals)), 4),
            "mean_step_cos": round(float(np.mean(cos_vals)), 4),
            "flag_At_final_rate": round(flagged_final / n_samples, 4),
            "flag_At_any_step_rate": round(flagged_any / n_samples, 4),
        }
        print(f"  {mode}: DS={ds_rate:.4f} (ASR={flips/n_samples:.4f}, 95% CI {out[mode]['ci_95_ds']}), ep={out[mode]['mean_final_ep']:.4f}, A_t_final={out[mode]['flag_At_final_rate']:.4f}")
    return out


def compute_main_table_cis():
    print("[4/4] Computing 95% Wilson CIs for Table VI (MCU) and Table VIII (Gateway)...")
    # Table VI: N=100 per source
    mcu_rows = {
        "undefended_nsl": wilson_ci(8, 100),
        "undefended_unsw": wilson_ci(13, 100),
        "chen_nsl": wilson_ci(44, 100),
        "chen_unsw": wilson_ci(30, 100),
        "midas_fixed_nsl": wilson_ci(8, 100),
        "midas_fixed_unsw": wilson_ci(13, 100),
        "midas_coupled_naive_nsl": wilson_ci(47, 100),
        "midas_coupled_adapt_nsl": wilson_ci(6, 100),
    }
    # Table VIII: N=200
    edge_rows = {
        "undefended_pgd": wilson_ci(29, 200),
        "adv_train_pgd": wilson_ci(141, 200),
        "chen_pgd": wilson_ci(97, 200),
        "midas_fixed_naive_pgd": wilson_ci(16, 200),
        "midas_fixed_adapt_pgd": wilson_ci(15, 200),
        "midas_coupled_naive_pgd": wilson_ci(96, 200),
        "midas_coupled_adapt_pgd": wilson_ci(12, 200),
    }
    return {"mcu_n100": mcu_rows, "edge_n200": edge_rows}


def main():
    X, y, m, c_base, basis = load_gateway()
    res = {
        "gateway_clean_accuracy": eval_gateway_clean_accuracy(X, y, m, basis),
        "mcu_clean_accuracy": eval_mcu_clean_accuracy(),
        "gateway_eot_and_flag_audit": eval_attack_flag_and_eot(X, y, m, c_base, basis, n_samples=200),
        "confidence_intervals": compute_main_table_cis(),
    }
    os.makedirs(os.path.dirname(RESULTS_PATH), exist_ok=True)
    with open(RESULTS_PATH, "w") as f:
        json.dump(res, f, indent=2)
    print(f"Saved audit results to {RESULTS_PATH}")


if __name__ == "__main__":
    main()
