"""Weekly retrain from the editions the editor actually sent; deploy only if better.

1. Stage A data from every edition with a sent version: the latest two edition
   days are the test, the two before them choose the best epoch, the rest train.
2. Fine-tune Stage A, then score it and the live model on the test days.
3. Deploy only when the new model finds at least as many of the editor's stories
   and has a better F1; refreeze (which runs the full test suite) or roll back.
4. Retrain the advisory story ranker on a fresh replay, under the same freeze.
The report in data/review/model_retrain records the outcome either way.
"""
from __future__ import annotations

import argparse
from datetime import date
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'scripts')]
PYTHON = sys.executable
ML_CONFIG = ROOT / 'config/intelligence/ml.yaml'
REPORTS = ROOT / 'data/processed/reports'
OUT = ROOT / 'data/review/model_retrain'


def edition_days() -> list[str]:
    """Days with both a sent version and the collected articles behind it."""
    days = {p.relative_to(REPORTS).parts[0] for p in REPORTS.glob('20*/window_1d/**/SENT_EDITION.json')}
    days |= {p.relative_to(REPORTS).parts[0] for p in REPORTS.glob('20*/window_1d/PUBLISHED_URLS.json')}
    index = ROOT / 'data/reference_editions/index.json'
    if index.is_file():
        days |= set(json.loads(index.read_text(encoding='utf-8')))
    return sorted(d for d in days if (REPORTS / d / 'window_1d/stakeholder_brief_v2_audit.json').is_file())


def splits(days: list[str]) -> tuple[set, set, set]:
    """Train on the older days; the two before the last three choose the epoch and cut-off; the last three test.

    23 Nov 2026: two test days (445 articles) were too few to tell models apart; three days
    (865 articles) found a retrain that beat the live model on both recall and precision.
    """
    if len(days) < 10:
        raise SystemExit(f'Only {len(days)} edition days: too few to train and test honestly.')
    return set(days[:-5]), set(days[-5:-3]), set(days[-3:])


def better(new: dict, live: dict) -> bool:
    """The deployment rule used for v8: no fewer of the editor's stories, and a better F1."""
    return new['keep_recall'] >= live['keep_recall'] and new['keep_f1'] > live['keep_f1']


def live_stage_a() -> str:
    text = ML_CONFIG.read_text(encoding='utf-8')
    block = text[text.index('stage_a:'):text.index('stage_b:')]
    return re.search(r'model_path:\s*"([^"]+)"', block).group(1)


def unfinished_run(max_age_days: int = 7) -> tuple[str, Path, Path] | None:
    """The latest training cut off after it saved a best epoch (stopped, or the task's time limit).

    17 Nov 2026: a retrain was killed by the 9-hour task limit late in its fourth epoch;
    the best model of the first three was saved. Finishing that run (score, deploy only
    if better, refreeze) takes minutes; training again from scratch takes ten hours.
    """
    root = ROOT / 'data/processed/relevance_two_stage'
    for output in sorted(root.glob('supervisory_relevance_auto_*_stage_a'), reverse=True):
        stamp = output.name.split('_')[3]
        if (OUT / f'{stamp}.json').is_file():
            return None  # the latest run with a result finished; nothing is pending
        try:
            age = (date.today() - date(int(stamp[:4]), int(stamp[4:6]), int(stamp[6:]))).days
        except ValueError:
            continue
        dataset = ROOT / 'data/training/datasets' / output.name
        if age <= max_age_days and (output / 'best_model/model.safetensors').is_file() and (dataset / 'test.csv').is_file():
            return stamp, dataset, output
    return None


def point_stage_a(model_path: str, model_id: str, best_epoch: int | None, validation_f1: float) -> str:
    """Point the live Stage A model at a new folder; returns the old config text for rollback."""
    original = ML_CONFIG.read_text(encoding='utf-8')
    head, rest = original[:original.index('stage_a:')], original[original.index('stage_a:'):]
    block, tail = rest[:rest.index('stage_b:')], rest[rest.index('stage_b:'):]
    block = re.sub(r'model_path:\s*"[^"]+"', f'model_path: "{model_path}"', block, count=1)
    block = re.sub(r'model_id:\s*"[^"]+"', f'model_id: "{model_id}"', block, count=1)
    if best_epoch is not None:
        block = re.sub(r'expected_best_epoch:\s*\S+', f'expected_best_epoch: {best_epoch}', block, count=1)
    block = re.sub(r'expected_validation_macro_f1:\s*\S+', f'expected_validation_macro_f1: {validation_f1:.4f}', block, count=1)
    ML_CONFIG.write_text(head + block + tail, encoding='utf-8')
    return original


def roll_back(deployed_config: str | None, restores: list[tuple[Path, Path]]) -> None:
    """Put back the Stage A config and every folder this run backed up before replacing it."""
    if deployed_config is not None:
        ML_CONFIG.write_text(deployed_config, encoding='utf-8')
    for live, backup in restores:
        if backup.exists():
            if live.exists():
                shutil.rmtree(live)
            shutil.copytree(backup, live)


def freeze() -> bool:
    result = subprocess.run([PYTHON, 'scripts/news_release_gate.py', 'freeze', '--operator', 'weekly retrain'], cwd=ROOT,
                            capture_output=True, text=True, encoding='utf-8', errors='replace')
    print(result.stdout[-400:])
    return result.returncode == 0 and '[FREEZE WRITTEN]' in result.stdout


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    # The best epoch has been the second or third; a fourth costs about 2.5 hours (23 Nov 2026).
    p.add_argument('--epochs', type=int, default=3)
    p.add_argument('--skip-ranker', action='store_true')
    p.add_argument('--fresh', action='store_true', help='Train from scratch even when a cut-off run could be finished.')
    a = p.parse_args()
    # Ten hours of CPU training must not be paused by idle sleep or hibernation; a locked,
    # dark screen is fine (23 Nov 2026). Released when the process ends.
    from keep_awake import stay_awake
    stay_awake(True)
    import csv
    csv.field_size_limit(10 ** 8)  # article bodies; a resumed run reads test.csv before any dataset build sets it
    from build_editorial_stage_a_dataset import build
    resume = None if a.fresh else unfinished_run()
    if resume:
        stamp, dataset, output = resume
        version = output.name
        report = {'date': stamp, 'version': version, 'deployed': False,
                  'resumed': f'finished on {date.today().isoformat()} from the best epoch saved before training was cut off'}
        print(f'[RESUME] Finishing the {stamp} retrain from its saved best model; no new training.', flush=True)
    else:
        stamp = date.today().strftime('%Y%m%d')
        version = f'supervisory_relevance_auto_{stamp}_stage_a'
        dataset = ROOT / 'data/training/datasets' / version
        output = ROOT / 'data/processed/relevance_two_stage' / version
        report = {'date': stamp, 'version': version, 'deployed': False}
        days = edition_days()
        train, validation, test = splits(days)
        report.update(train_days=sorted(train), validation_days=sorted(validation), test_days=sorted(test))
        build(Path.home() / 'Downloads', dataset, train, validation, test, 2.5, 42, 3.0, ai_rows=False)
        subprocess.run([PYTHON, 'scripts/run_finbert_two_stage_finetune.py', '--task', 'stage-a', '--dataset-root', str(dataset),
                        '--output-root', str(output), '--epochs', str(a.epochs), '--scheduler-epochs', str(a.epochs),
                        '--max-body-chunks', '3', '--seed', '42'], cwd=ROOT, check=True)
    # Compare the live model with this and the recent retrains on the held-out days, and deploy
    # the best one that finds at least as many of the editor's stories (23 Nov 2026: a retrain
    # stopped on 16 Nov beat the live model; the old two-model check never looked at it).
    from select_stage_a_model import select
    split_manifest = json.loads((dataset / 'manifest.json').read_text(encoding='utf-8'))
    selection = select(set(split_manifest['validation_days']), set(split_manifest['test_days']),
                       log=lambda m: print(m, flush=True))
    results = {r['model']: r['default'] for r in selection['results']}
    new_path = str((output / 'best_model').relative_to(ROOT)).replace('\\', '/')
    report['live'] = {'model_path': selection['live'], **results[selection['live']]}
    report['new'] = {'model_path': new_path, **results.get(new_path, {})}
    report['selection'] = {k: selection[k] for k in ('calibration_days', 'test_days', 'test_rows', 'test_keep', 'recommended')}
    deployed_config = None
    ranker = ROOT / 'data/processed/story_ranker'
    ranker_backup = ROOT / 'data/processed/story_ranker_previous'
    second = ROOT / 'data/processed/second_look'
    second_backup = ROOT / 'data/processed/second_look_previous'
    restores = []  # (live folder, its backup) taken by this run, so a stale backup is never restored
    # 13 Dec 2026: the replay failed after the new Stage A model was written into ml.yaml, and
    # the retrain stopped there with no freeze and no rollback. Any failure after the switch now
    # puts the previous model, ranker and second look back before it is reported.
    try:
        chosen = selection['recommended']
        if chosen != selection['live']:
            folder = ROOT / Path(chosen).parent
            metrics = json.loads((folder / 'best_validation_metrics.json').read_text(encoding='utf-8'))
            # A run cut off mid-training has no manifest; its best epoch is not recorded.
            manifest_path = folder / 'run_manifest.json'
            manifest = json.loads(manifest_path.read_text(encoding='utf-8')) if manifest_path.is_file() else {}
            best_epoch = manifest.get('best_epoch')
            chosen_stamp = folder.name.split('_')[3]
            deployed_config = point_stage_a(chosen, f'stage_a_auto_{chosen_stamp}_' + (f'epoch{best_epoch}' if best_epoch else 'selected'),
                                            int(best_epoch) if best_epoch else None, float(metrics['macro_f1']))
            report.update(deployed=True, deployed_model=chosen, deployed_result=results[chosen])
        if not a.skip_ranker:
            if ranker_backup.exists():
                shutil.rmtree(ranker_backup)
            shutil.copytree(ranker, ranker_backup)
            restores.append((ranker, ranker_backup))
            replay = Path.home() / 'AppData/Local/Temp' / f'rt{stamp}'
            subprocess.run([PYTHON, 'scripts/replay_editions.py', '--out', str(replay)], cwd=ROOT, check=True)
            subprocess.run([PYTHON, 'scripts/train_story_ranker.py', '--replay', str(replay)], cwd=ROOT, check=True)
            report['ranker'] = json.loads((ranker / 'metrics.json').read_text(encoding='utf-8'))
        # The second-look word model learns from every sent edition, this week's included (3 Dec 2026).
        if second.exists():
            if second_backup.exists():
                shutil.rmtree(second_backup)
            shutil.copytree(second, second_backup)
            restores.append((second, second_backup))
        subprocess.run([PYTHON, 'scripts/train_second_look.py', '--dataset', str(dataset)], cwd=ROOT, check=True)
        report['second_look'] = json.loads((second / 'metadata.json').read_text(encoding='utf-8'))
        if not freeze():
            # A failed test suite leaves production exactly as it was.
            roll_back(deployed_config, restores)
            report.update(deployed=False, rolled_back='freeze failed: tests did not pass')
            freeze()
    except BaseException:
        roll_back(deployed_config, restores)
        print('[RETRAIN FAILED] rolled back to the previous models; see the error below.', flush=True)
        raise
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f'{stamp}.json').write_text(json.dumps(report, indent=1), encoding='utf-8')
    if report['deployed']:
        d = report['deployed_result']
        verdict = f"deployed {Path(report['deployed_model']).parent.name}: recall {d['keep_recall']} F1 {d['keep_f1']}"
    else:
        verdict = f"kept the live model: new recall {report['new'].get('keep_recall')} F1 {report['new'].get('keep_f1')}"
    print(f"[RETRAIN] {verdict} vs live recall {report['live']['keep_recall']} F1 {report['live']['keep_f1']} "
          f"({selection['test_rows']} articles, {len(selection['test_days'])} unseen days)")


if __name__ == '__main__':
    main()
    # Torch worker threads can crash interpreter shutdown on Windows and turn a finished
    # retrain into exit code 1 (18 Nov 2026); everything is written by now.
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(0)
