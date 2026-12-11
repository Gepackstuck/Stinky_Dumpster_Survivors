"""Bounded analyst-guided exploration. Never edits the champion or fitness."""
import re

BOT_KEYS = {'danger_pad', 'proj_w', 'crowd_w', 'boss_w', 'early_pad', 'dash_save',
            'dash_low_hp', 'dash_melee_dist', 'dash_proj_dist', 'low_hp_pad'}


def guide(samples, mean, keys, rng, reports, code_sha, balance_sha):
    selected = []
    for report in reports:
        provenance = report.get('provenance', {})
        if report.get('status') != 'ready' or report.get('quality_protocol') != 'text-v1' or provenance.get('code_sha256') != code_sha or provenance.get('balance_sha256') != balance_sha:
            continue
        text = ' '.join(x['text'] for x in report.get('analysis', {}).get('experiments', []))
        mentioned = BOT_KEYS.intersection(re.findall(r'[a-z][a-z0-9_]+', text.lower()))
        if mentioned:
            selected.append((report['id'], mentioned))
    if not selected:
        return samples, {'status': 'waiting', 'report_ids': [], 'keys': [], 'candidates': []}
    focus = set.union(*(s[1] for s in selected))
    indices = [i for i, (part, key, lo, hi) in enumerate(keys) if part == 'brain' and key.split('@')[0] in focus]
    samples = [list(row) for row in samples]
    # At most two exploratory candidates, within normalized existing ranges.
    # Ordinary CMA candidates and c0 remain untouched, no direction is asserted.
    chosen = list(range(max(0, len(samples)-2), len(samples)))
    for row in chosen:
        for i in indices:
            samples[row][i] = min(1., max(0., mean[i] + rng.uniform(-.12, .12)))
    return samples, {'status': 'exploration', 'report_ids': sorted(s[0] for s in selected),
                     'keys': sorted(focus), 'candidates': [i+1 for i in chosen],
                     'note': 'Hypothesis-driven exploration only; fixed fitness and champion gate decide improvement.'}
