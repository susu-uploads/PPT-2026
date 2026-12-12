"""Один прогрев и 30 измерений: основная или расширенная серия в .cache/."""
import argparse
from datetime import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import re
import statistics
import subprocess

parser = argparse.ArgumentParser(description='Измерение времени вычисления π для вопроса 8.')
series = parser.add_mutually_exclusive_group()
series.add_argument('--mpi-extension', action='store_true', help='Продолжить MPI-серию до 256 процессов и выполнить контрольные повторы 64, 256, 192 и 64 процессов.')
series.add_argument('--scaling-extension', action='store_true', help='Сравнить OpenMP, MPI и гибрид на 64, 128 и 256 исполнителях с контрольными повторами.')
args = parser.parse_args()

BASE = Path(__file__).resolve().parent
BUILD = BASE / '.cache/build'
OUTPUT = BASE / '.cache' / ('scaling-extension.json' if args.scaling_extension else 'mpi-extension.json' if args.mpi_extension else 'measurements.json')
N = 1000000000
MEASURED_RUNS = 30
STARTED_AT = datetime.now().astimezone().isoformat()
rows = []

def measure(command, threads=1):
    """Проверить результат каждого запуска и вернуть 30 внутренних измерений времени."""
    samples = []
    for attempt in range(MEASURED_RUNS + 1):
        env = dict(os.environ, OMP_NUM_THREADS=str(threads), OMP_DYNAMIC='FALSE', OMP_PROC_BIND='FALSE')
        result = subprocess.run(command, stdin=subprocess.DEVNULL, text=True, capture_output=True, env=env, timeout=120)
        if result.returncode:
            raise RuntimeError(result.stderr)
        pi = re.search(r'pi = ([0-9.]+)', result.stdout)
        if pi is None or abs(float(pi[1]) - math.pi) >= 1e-8:
            raise AssertionError(result.stdout)
        value = float(re.search(r'Time = ([0-9.]+)', result.stdout)[1])
        if not math.isfinite(value) or value <= 0:
            raise AssertionError(result.stdout)
        if attempt:
            samples.append(value)
    return samples

def save():
    """Сохранить исходные измерения, из которых вычисляются таблицы отчёта."""
    path = OUTPUT
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps({
        'started_at': STARTED_AT,
        'measured_at': datetime.now().astimezone().isoformat(),
        'warmups': 1,
        'measured_runs': MEASURED_RUNS,
        'mpi_distribution': 'round-robin',
        'source_sha256': {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in sorted(BASE.glob('question-8-*.cpp'))},
        'rows': rows,
    }, ensure_ascii=False, indent=2) + '\n')

if args.scaling_extension:
    configurations = [('serial', 1, 1), ('openmp', 1, 64), ('mpi', 64, 1), ('hybrid', 8, 8)]
    configurations += [('openmp', 1, 128), ('mpi', 128, 1)]
    configurations += [('hybrid', p, k) for p, k in [(4, 32), (8, 16), (16, 8), (32, 4)]]
    configurations += [('openmp', 1, 256), ('mpi', 256, 1)]
    configurations += [('hybrid', p, k) for p, k in [(4, 64), (8, 32), (16, 16), (32, 8), (64, 4)]]
    configurations += [('openmp', 1, 64), ('mpi', 64, 1), ('hybrid', 8, 8), ('serial', 1, 1)]
elif args.mpi_extension:
    configurations = [('mpi', p, 1) for p in [64, 96, 128, 192, 256, 64, 256, 192, 64]]
else:
    configurations = [('serial', 1, 1)] + [('openmp', 1, k) for k in [1, 2, 4, 8, 16, 32, 64]]
    configurations += [('mpi', p, 1) for p in [1, 2, 4, 8, 16, 32, 64]]
    configurations += [('hybrid', p, k) for p, k in [
        (1, 1), (2, 2), (2, 4), (4, 2), (2, 8), (4, 4), (8, 2), (4, 8), (8, 4), (8, 8),
    ]]

for mode, p, k in configurations:
    if mode == 'serial':
        command = [str(BUILD / 'question-8-1'), str(N)]
    elif mode == 'openmp':
        command = [str(BUILD / 'question-8-2'), str(N), str(k)]
    elif mode == 'mpi':
        command = [str(BUILD / 'question-8-3'), str(N)]
    else:
        command = [str(BUILD / 'question-8-4'), str(N), str(k)]
    if mode in ('mpi', 'hybrid'):
        command = ['mpirun', '--bind-to', 'none', '--oversubscribe', '-np', str(p), *command]
    samples = measure(command, threads=k)
    row = {
        'n': N,
        'mode': mode,
        'processes': p,
        'threads': k,
        'command': command,
        'seconds': samples,
        'mean': statistics.mean(samples),
    }
    rows.append(row)
    print(N, mode, p, k, f"{row['mean']:.9f}", flush=True)
    save()
