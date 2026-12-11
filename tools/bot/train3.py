#!/usr/bin/env python3
"""ОБУЧЕНИЕ БОТА v3: sep-CMA-ES вместо простого ГА, ранний отсев (successive halving), нейросеть закупки, контрольный набор, A/B и поиск эксплойтов по расписанию.
Геном: 22 манёвра x 4 стиля билда (ближний бой, стрельба, аура, постройки; бот смешивает их по составу оружия) + 71 параметр закупки + 177 весов нейросети оценки предложений магазина (добавка к ручной оценке, при нулевых весах не влияет).
Поколение: кандидат 0 = текущее среднее CMA (для контроля), остальные - выборка. Этап 1: 6 условий (по одному на danger) всем; худшая половина отсеивается;
этап 2: ещё 6 условий выжившим. Ранги идут в обновление CMA. Раз в 4 поколения - контрольный набор (36 фиксированных условий), A/B-ротация предметов;
раз в 8 - пробы-эксплойты (бот стоит на месте / без рывка).
  python3 tools/bot/train3.py --resume_dir <папка> --gens 0 --until_converged --balance_file tools/bot/balance_override.json"""
import argparse, glob, itertools, json, math, os, random, subprocess, sys, time, statistics
sys.path.insert(0, os.path.dirname(__file__))
from pool import Pool, godot_cmd, ROOT, wait_pause
from train import RANGES as BRAIN_RANGES, DEFAULT as BRAIN_DEFAULT
from train2 import PRANGES, POLICY_DEFAULTS, update_values
from botlib import load_runs, normalize, mean_by_danger
import ceiling
from pathlib import Path
from training_guard import ChampionStore, atomic_json, freeze, verify, policy_tag
from champion_gate import review

HERE = os.path.dirname(os.path.abspath(__file__))
BRAIN = os.path.join(HERE, "brain.json")
POLICY = os.path.join(HERE, "policy.json")
STYLES = ["melee", "ranged", "aura", "structure"]
META = json.load(open(os.path.join(HERE, "meta.json")))
HEROES = META["heroes"]
TRAIN_CONDS = [(h, d, f) for h, d, f in (
    ("hobo", 0, ""), ("squid", 1, ""), ("janitor", 2, "stink_lamp"), ("uncle_vitya", 3, ""),
    ("punk", 3, ""), ("granny", 4, ""), ("guard", 4, ""), ("student", 5, ""),
    ("plumber", 3, ""), ("dacha", 4, "turret"), ("cat", 5, ""), ("pigeon", 5, "")) if h in HEROES]
BENCH_CONDS = [(h, i % 6) for i, h in enumerate(HEROES)]
SEED_TRAIN = 730000
SEED_BENCH = 760000


def cond_seed(base, idx):
    """Сид условия: один и тот же в каждом поколении, чтобы поколения были сравнимы."""
    return base + idx * 17
NET_N = 20 * 8 + 8 * 2 + 1
NET_RANGE = (-3.0, 3.0)
KEYS = [("brain", f"{k}@{st}", lo, hi) for st in STYLES for k, (lo, hi) in BRAIN_RANGES.items()] + [("params", k, lo, hi) for k, (lo, hi) in PRANGES.items()] + [("net", i, NET_RANGE[0], NET_RANGE[1]) for i in range(NET_N)]
N = len(KEYS)
NET_START = N - NET_N


def to_vec(g):
    out = []
    for part, k, lo, hi in KEYS:
        v = g["net"][k] if part == "net" else g[part][k]
        out.append(min(1.0, max(0.0, (v - lo) / (hi - lo))))
    return out


def to_genome(x, items, weapons):
    g = {"brain": {}, "params": {}, "net": [0.0] * NET_N, "items": items, "weapons": weapons}
    for xi, (part, k, lo, hi) in zip(x, KEYS):
        v = lo + xi * (hi - lo)
        if part == "net":
            g["net"][k] = v
        else:
            g[part][k] = v
    return g


def write_genome(g, d_brain, d_policy):
    atomic_json(d_brain, {k: round(v, 3) for k, v in g["brain"].items()})
    atomic_json(d_policy, {"params": {k: round(v, 4) for k, v in g["params"].items()}, "items": {k: round(v, 3) for k, v in g["items"].items()},
               "weapons": {k: round(v, 3) for k, v in g["weapons"].items()}, "net": [round(v, 4) for v in g["net"]]})


def read_genome_files(brain_path, policy_path):
    g = {"brain": {f"{k}@{st}": v for st in STYLES for k, v in BRAIN_DEFAULT.items()}, "params": dict(POLICY_DEFAULTS), "net": [0.0] * NET_N, "items": {}, "weapons": {}}
    if os.path.exists(brain_path):
        saved = json.load(open(brain_path))
        for st in STYLES:
            for k in BRAIN_DEFAULT:
                g["brain"][f"{k}@{st}"] = saved.get(f"{k}@{st}", saved.get(k, g["brain"][f"{k}@{st}"]))
    if os.path.exists(policy_path):
        pj = json.load(open(policy_path))
        g["params"].update(pj.get("params", {})); g["items"] = pj.get("items", {}); g["weapons"] = pj.get("weapons", {})
        if len(pj.get("net", [])) == NET_N:
            g["net"] = pj["net"]
    return g


class SepCMA:
    def __init__(self, mean, sigma, lam, rng, sig_scale):
        self.n = len(mean)
        self.m = list(mean)
        self.sigma = sigma
        self.lam = lam
        self.rng = rng
        self.C = [s * s for s in sig_scale]
        self.ps = [0.0] * self.n
        self.pc = [0.0] * self.n
        self.t = 0
        self._consts()

    def _consts(self):
        n = self.n
        mu = self.lam // 2
        w = [math.log(mu + 0.5) - math.log(i + 1) for i in range(mu)]
        sw = sum(w)
        self.w = [x / sw for x in w]
        self.mu = mu
        self.mueff = 1.0 / sum(x * x for x in self.w)
        self.cs = (self.mueff + 2) / (n + self.mueff + 5)
        self.ds = 1 + 2 * max(0, math.sqrt((self.mueff - 1) / (n + 1)) - 1) + self.cs
        self.cc = (4 + self.mueff / n) / (n + 4 + 2 * self.mueff / n)
        self.c1 = 2 / ((n + 1.3) ** 2 + self.mueff) * (n + 2) / 3
        self.cmu = min(1 - self.c1, 2 * (self.mueff - 2 + 1 / self.mueff) / ((n + 2) ** 2 + self.mueff)) * (n + 2) / 3
        self.chi = math.sqrt(n) * (1 - 1 / (4 * n) + 1 / (21 * n * n))

    def sample(self, count):
        xs = []
        for _ in range(count):
            z = [self.rng.gauss(0, 1) for _ in range(self.n)]
            xs.append([min(1.0, max(0.0, self.m[i] + self.sigma * math.sqrt(self.C[i]) * z[i])) for i in range(self.n)])
        return xs

    def update(self, xs, order):
        n = self.n
        ys = [[(x[i] - self.m[i]) / self.sigma for i in range(n)] for x in xs]
        sel = [ys[i] for i in order[: self.mu]]
        ysel = [sum(self.w[k] * sel[k][i] for k in range(self.mu)) for i in range(n)]
        self.m = [min(1.0, max(0.0, self.m[i] + self.sigma * ysel[i])) for i in range(n)]
        self.t += 1
        sc = math.sqrt(self.cs * (2 - self.cs) * self.mueff)
        self.ps = [(1 - self.cs) * self.ps[i] + sc * ysel[i] / math.sqrt(self.C[i]) for i in range(n)]
        pn = math.sqrt(sum(p * p for p in self.ps))
        hsig = 1.0 if pn / math.sqrt(1 - (1 - self.cs) ** (2 * self.t)) / self.chi < 1.4 + 2 / (n + 1) else 0.0
        cc = self.cc
        self.pc = [(1 - cc) * self.pc[i] + hsig * math.sqrt(cc * (2 - cc) * self.mueff) * ysel[i] for i in range(n)]
        for i in range(n):
            rank_mu = sum(self.w[k] * sel[k][i] ** 2 for k in range(self.mu))
            self.C[i] = max(1e-6, (1 - self.c1 - self.cmu) * self.C[i] + self.c1 * (self.pc[i] ** 2 + (1 - hsig) * cc * (2 - cc) * self.C[i]) + self.cmu * rank_mu)
        self.sigma = min(0.5, max(0.003, self.sigma * math.exp(self.cs / self.ds * (pn / self.chi - 1))))

    def state(self):
        return {"m": self.m, "sigma": self.sigma, "C": self.C, "ps": self.ps, "pc": self.pc, "t": self.t}

    def load(self, st):
        self.m, self.sigma, self.C, self.ps, self.pc, self.t = st["m"], st["sigma"], st["C"], st["ps"], st["pc"], st["t"]


def run_pool(title, jobs, n_jobs, status):
    for attempt in range(3):
        todo = [j for j in jobs() if True]
        if not todo:
            return
        Pool(title + (f" (повтор {attempt})" if attempt else ""), n_jobs, status).run(todo)
    if jobs():
        raise RuntimeError("Incomplete farm: refusing to update training state")


def done_file(d, seed):
    return os.path.exists(os.path.join(d, f"pro_s{seed}_r0.json"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gens", type=int, default=0); ap.add_argument("--pop", type=int, default=16)
    ap.add_argument("--jobs", type=int, default=11); ap.add_argument("--seed", type=int, default=5)
    ap.add_argument("--dangers", default="0,1,2,3,4,5"); ap.add_argument("--explore", type=float, default=4.0); ap.add_argument("--lr", type=float, default=0.6)
    ap.add_argument("--sigma", type=float, default=0.12); ap.add_argument("--tag", default="")
    ap.add_argument("--resume_dir", default=None); ap.add_argument("--balance_file", default=None)
    ap.add_argument("--until_converged", action="store_true"); ap.add_argument("--min_run_gens", type=int, default=0)
    ap.add_argument("--bench_every", type=int, default=1); ap.add_argument("--probe_every", type=int, default=8)
    ap.add_argument("--analyst_guided", action="store_true", help="Use validated local reports to focus at most two exploratory candidates")
    ap.add_argument("--initial_pair", help="Pinned brain/policy folder for the initial population")
    a = ap.parse_args()
    rng = random.Random(a.seed + int(time.time()) % 100000)
    stop_file = os.path.join(HERE, "STOP")
    if a.resume_dir:
        run_dir = os.path.abspath(a.resume_dir)
        os.makedirs(run_dir, exist_ok=True)
    else:
        run_dir = os.path.join(ROOT, "tools", "_bot_runs", "train2_" + time.strftime("%Y%m%d_%H%M%S") + (("_" + a.tag) if a.tag else ""))
        os.makedirs(run_dir)
    meta_path = os.path.join(run_dir, "meta.json")
    if not os.path.exists(meta_path):
        accepted = json.load(open(a.balance_file)) if a.balance_file and os.path.exists(a.balance_file) else {}
        json.dump({"started": time.strftime("%Y-%m-%d %H:%M:%S"), "pop": a.pop, "dangers": a.dangers, "sigma": a.sigma, "balance_override": accepted}, open(meta_path, "w"), ensure_ascii=False, indent=1)
    base = read_genome_files(str(Path(a.initial_pair)/'brain.json'), str(Path(a.initial_pair)/'policy.json')) if a.initial_pair else read_genome_files(BRAIN, POLICY)
    frozen = freeze(run_dir, a.balance_file)
    balance = os.path.join(run_dir, "frozen", "balance.json")
    store = ChampionStore(run_dir)
    if not (store.root / "current.json").exists():
        initial = Path(run_dir) / "initial"
        initial.mkdir(exist_ok=True)
        write_genome(base, str(initial / "brain.json"), str(initial / "policy.json"))
        store.save(initial, frozen, {"status": "initial_baseline"}, initial=True)
    store.current()  # Validate the committed pair before doing any work.
    sig_scale = [1.0] * NET_START + [0.15] * NET_N
    cma = SepCMA(to_vec(base), a.sigma, a.pop - 1, rng, sig_scale)
    state_path = os.path.join(run_dir, "cma_state.json")
    st = json.load(open(state_path)) if os.path.exists(state_path) else {"gen": 0, "cma": None, "pending": None, "shared": {"items": base["items"], "weapons": base["weapons"]}, "gen_total": 0}
    if st["cma"]:
        cma.load(st["cma"])
    shared = st["shared"]
    history = []
    gens_run = 0
    status = lambda: "Обучение v3 (sep-CMA-ES):\n" + "\n".join("- " + h for h in history[-10:])
    if st.get("pending_review"):
        pending = st["pending_review"]
        review(run_dir, pending["candidate"], pending["gen"], HEROES, a.jobs, run_pool, status)
        st["pending_review"] = None
        atomic_json(state_path, st)
    for gen in itertools.count(st["gen"]):
        if a.gens and gens_run >= a.gens:
            break
        wait_pause(stop_file)
        if os.path.exists(stop_file):
            break
        verify(Path(run_dir) / "frozen/manifest.json")
        generation_started = time.time()
        if st["pending"] and st["pending"]["gen"] == gen:
            xs = st["pending"]["xs"]
        else:
            xs = cma.sample(a.pop - 1)
            if a.analyst_guided:
                import local_analyst
                from analyst_guidance import guide
                xs, guidance = guide(xs, cma.m, KEYS, rng, local_analyst.reports(), frozen['code_sha256'], frozen['balance_sha256'])
                atomic_json(Path(run_dir) / f"analyst_focus_g{gen:04d}.json", guidance)
            st["pending"] = {"gen": gen, "xs": xs}
            atomic_json(state_path, st)
        vecs = [list(cma.m)] + xs
        genomes = [to_genome(v, shared["items"], shared["weapons"]) for v in vecs]
        dirs = []
        for i, g in enumerate(genomes):
            d = os.path.join(run_dir, f"g{gen:02d}_c{i}")
            if not os.path.exists(os.path.join(d, "brain.json")):
                os.makedirs(d, exist_ok=True)
                write_genome(g, os.path.join(d, "brain.json"), os.path.join(d, "policy.json"))
            dirs.append(d)

        def jobs_for(cands, idxs):
            def make():
                out = []
                for i in cands:
                    for j in idxs:
                        hero, danger, give = TRAIN_CONDS[j]
                        seed = cond_seed(SEED_TRAIN, j)
                        if not done_file(dirs[i], seed):
                            extra = (f"--give={give}",) if give else ()
                            out.append((godot_cmd("pro", seed, 1, dirs[i], hero, os.path.join(dirs[i], "brain.json"), str(danger), os.path.join(dirs[i], "policy.json"), a.explore, balance, extra),
                                        os.path.join(dirs[i], f"log_{seed}.log"), f"c{i}"))
                return out
            return make

        title = f"Обучение v3: поколение {gen + 1}"
        run_pool(title + " этап 1", jobs_for(range(len(dirs)), range(0, 6)), a.jobs, status)
        stage1_sec = time.time() - generation_started
        runs1 = [load_runs(d) for d in dirs]
        normalize([r for rs in runs1 for r in rs])
        partial = [mean_by_danger(rs) if rs else -9.0 for rs in runs1]
        keep = {0} | set(sorted(range(1, len(dirs)), key=lambda i: -partial[i])[: max(2, (len(dirs) - 1) // 2)])
        run_pool(title + " этап 2", jobs_for(sorted(keep), range(6, 12)), a.jobs, status)
        stage2_sec = time.time() - generation_started - stage1_sec
        runs = [load_runs(d) for d in dirs]
        normalize([r for rs in runs for r in rs])
        full = [mean_by_danger(rs) if rs else -9.0 for rs in runs]
        score = [full[i] + (100.0 if i in keep else 0.0) for i in range(len(dirs))]
        order = sorted(range(1, len(dirs)), key=lambda i: -score[i])
        cma.update(xs, [i - 1 for i in order])
        wins = sum(r["result"] == "win" for rs in runs for r in rs)
        total = sum(len(rs) for rs in runs)
        line = (f"поколение {gen + 1}: контроль(среднее) {full[0]:+.2f}z, лучший {max(full[1:]):+.2f}z, побед {wins}/{total} ({100 * wins / max(total, 1):.0f}%), "
                f"σ {cma.sigma:.3f}, выжили {len(keep)} из {len(dirs)}")
        print(line, flush=True); history.append(line)
        recent = []
        for gg in range(max(0, gen - 3), gen + 1):
            rs = [r for d in glob.glob(os.path.join(run_dir, f"g{gg:02d}_c*")) for r in load_runs(d)]
            normalize(rs)
            recent += rs
        best = to_genome(cma.m, shared["items"], shared["weapons"])
        update_values(recent, best, a.lr, a.explore)
        shared = {"items": best["items"], "weapons": best["weapons"]}
        candidate = Path(run_dir) / f"candidate_g{gen:04d}"
        candidate.mkdir(exist_ok=True)
        write_genome(best, str(candidate / "brain.json"), str(candidate / "policy.json"))
        # Only the six common conditions of all candidates enter the trend.
        rates = {}
        for j in range(6):
            seed = cond_seed(SEED_TRAIN, j)
            hero, danger, _ = TRAIN_CONDS[j]
            rows = [r for rs in runs for r in rs if r["seed"] == seed and r["hero"] == hero and r["danger"] == danger
                    and r.get("experiment_balance") == frozen["balance_sha256"] and r.get("experiment_code") == frozen["code_sha256"]]
            if len(rows) != a.pop:
                raise RuntimeError("Generation conditions do not match frozen protocol")
            rates[f"{seed}:{hero}:{danger}"] = statistics.mean(r["result"] == "win" for r in rows)
        atomic_json(Path(run_dir) / f"generation_{gen:04d}.json", {"gen": gen, **frozen, "protocol": f"common6-pop{a.pop}-explore{a.explore}",
                    "condition_rates": rates, "stage1_sec": stage1_sec, "stage2_sec": stage2_sec, "training_sec": time.time() - generation_started})
        st.update({"gen": gen + 1, "cma": cma.state(), "pending": None, "shared": shared, "gen_total": gen + 1,
                   "pending_review": {"candidate": str(candidate), "gen": gen}})
        atomic_json(state_path, st)
        review(run_dir, candidate, gen, HEROES, a.jobs, run_pool, status)
        st["pending_review"] = None
        atomic_json(state_path, st)
        gens_run += 1
        if (gen + 1) % a.bench_every == 0:
            bench_dir = os.path.join(run_dir, f"bench_g{gen:02d}")
            os.makedirs(bench_dir, exist_ok=True)
            write_genome(best, os.path.join(bench_dir, "brain.json"), os.path.join(bench_dir, "policy.json"))
            bench_jobs = lambda: [(godot_cmd("pro", cond_seed(SEED_BENCH, j), 1, bench_dir, h, os.path.join(bench_dir, "brain.json"), str(d), os.path.join(bench_dir, "policy.json"), 0.0, balance),
                                   os.path.join(bench_dir, f"log_{cond_seed(SEED_BENCH, j)}.log"), "bench") for j, (h, d) in enumerate(BENCH_CONDS) if not done_file(bench_dir, cond_seed(SEED_BENCH, j))]
            run_pool(f"Контрольный набор (все {len(BENCH_CONDS)} героев) после поколения {gen + 1}", bench_jobs, a.jobs, status)
            # Item A/B and probes use mutable global files; keep them out of the
            # frozen training pipeline until they accept an explicit champion.
        json.dump(history[-50:], open(os.path.join(run_dir, "history.json"), "w"), ensure_ascii=False)
        if os.path.exists(stop_file):
            print("найден tools/bot/STOP: останавливаюсь после этого поколения", flush=True)
            break
        if a.until_converged and gens_run >= a.min_run_gens:
            ok, why = ceiling.converged(run_dir)
            print(f"сходимость: {why}", flush=True)
            if ok:
                print("плато текущего поиска; баланс остаётся замороженным", flush=True)
                sys.exit(10)
    print("готово", flush=True)


if __name__ == "__main__":
    main()
