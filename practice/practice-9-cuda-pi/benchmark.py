"""Сравнение шести реализаций прямой суммы Дирихле на одних данных."""
import argparse
import csv
import io
import os
from pathlib import Path
import re
from statistics import mean
import subprocess

BASE = Path(__file__).resolve().parent
CACHE = BASE / '.cache'
BUILD = CACHE / 'DirichletBuild'
BIN = BUILD / 'Build/Products/Release'
GROUPS = [2 ** i for i in range(16)]
THREADS = [2 ** i for i in range(4, 11)]
CPP = 'task-9-default-cpp'
SWIFT = 'task-9-default-swift'
OPENMP = 'task-9-openmp'
MPI = 'task-9-mpi'
HYBRID = 'task-9-mpi-openmp'
METAL = 'task-9-metal'
FIELDS = ['target', 'n', 'processes', 'groups', 'threads']


def build():
    CACHE.mkdir(exist_ok=True)
    os.environ.setdefault('DEVELOPER_DIR', '/Applications/Xcode.app/Contents/Developer')
    subprocess.run(['xcodebuild', '-quiet', '-project', 'PPTPractice9.xcodeproj', '-scheme', 'task-9',
                    '-configuration', 'Release', '-destination', 'platform=macOS,arch=arm64',
                    '-derivedDataPath', BUILD, 'build'], cwd=BASE, check=True)


def configurations(quick):
    configs = [(CPP, 1, 1), (SWIFT, 1, 1)]
    if quick:
        return configs + [(OPENMP, 1, 8), (MPI, 8, 1), (HYBRID, 2, 4), (HYBRID, 4, 2), (METAL, 512, 512)]

    sizes = [2 ** i for i in range(11)]
    configs += [(OPENMP, 1, t) for t in sizes]
    configs += [(MPI, p, 1) for p in sizes]
    # При заданном числе исполнителей перебираем все пары процессов и потоков.
    configs += [(HYBRID, p, count // p) for count in sizes for p in sizes if p <= count]
    configs += [(METAL, g, t) for g in GROUPS for t in THREADS]
    return configs


def cpu(n, target, processes, threads, runs):
    command = [BIN / target, str(n)]
    env = dict(os.environ, OMP_NUM_THREADS=str(threads), OMP_DYNAMIC='FALSE', OMP_PROC_BIND='FALSE')
    if target in (OPENMP, HYBRID):
        command.append(str(threads))
    if target in (MPI, HYBRID):
        command = ['/opt/homebrew/bin/mpirun', '--bind-to', 'none', '--oversubscribe', '-np', str(processes), *command]
        if processes >= 256:
            env['PMIX_MCA_pmix_maxfd'] = '8192'

    for attempt in range(runs + 1):
        output = subprocess.check_output(command, text=True, env=env, timeout=300)
        result = re.search(rf'D\({n}\) = (\d+)\s+Time = (\d+\.\d+)\s*$', output)
        if not result:
            raise RuntimeError(output)
        if attempt == 0:
            warmup = int(result[1])
        elif int(result[1]) != warmup:
            raise ValueError(output)
        else:
            yield dict(target=target, n=n, processes=processes, threads=threads,
                       total=int(result[1]), time_ms=float(result[2]) * 1000)


def metal(n, grid):
    # Один вызов Metal даёт пять замеров для каждой сетки после прогрева.
    args = [str(x) for _, groups, threads in grid for x in (groups, threads)]
    output = subprocess.check_output([BIN / METAL, '--csv', str(n), *args], text=True)
    for row in csv.DictReader(io.StringIO(output)):
        yield dict(target=METAL, n=int(row['n']), groups=int(row['groups']), threads=int(row['threads']),
                   total=int(row['total']), time_ms=float(row['time_ms']), gpu_ms=float(row['gpu_ms']))


def measure(n, samples, runs):
    for (target, p, t), rows in samples.items():
        if target != METAL and len(rows) < runs:
            print(f'{target} {p} × {t}', flush=True)
            yield from cpu(n, target, p, t, runs - len(rows))

    for batch in range(runs // 5):
        grid = [key for key, rows in samples.items() if key[0] == METAL and len(rows) < runs]
        if not grid:
            break
        print(f'Metal, проход {batch + 1} из {runs // 5}', flush=True)
        if batch % 2:
            grid.reverse()
        for row in metal(n, grid):
            if len(samples[METAL, row['groups'], row['threads']]) < runs:
                yield row


def summary(path, samples, runs):
    baseline = mean(float(s['time_ms']) for s in samples[CPP, 1, 1])
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=[*FIELDS, 'workers', 'total', 'mean_ms', 'mean_gpu_ms', 'speedup'])
        writer.writeheader()
        for (target, size, threads), rows in samples.items():
            if len(rows) != runs:
                raise ValueError(f'{target} {size} × {threads}: получено {len(rows)} из {runs} замеров')
            row = {field: rows[0].get(field) for field in FIELDS}
            elapsed = mean(float(s['time_ms']) for s in rows)
            # Учитываем полное время Metal, включая отправку команд и чтение ответа.
            row.update(workers=size * threads, total=rows[0]['total'], mean_ms=elapsed, speedup=baseline / elapsed)
            if target == METAL:
                row['mean_gpu_ms'] = mean(float(s['gpu_ms']) for s in rows)
            writer.writerow(row)
            print(f"{target:22} {size:5} × {threads:<4} {elapsed:11.6f} мс  {row['speedup']:.2f}×")


def experiment(n, quick, resume):
    runs = 5 if quick else 30
    name = f"dirichlet-{n}-all" + ("-quick" if quick else "")
    raw = CACHE / f'{name}.csv'
    result = CACHE / f'{name}-summary.csv'
    samples = {config: [] for config in configurations(quick)}
    expected = None

    def record(row):
        nonlocal expected
        key = row['target'], int(row.get('processes') or row['groups']), int(row['threads'])
        rows = samples[key]
        if expected is None:
            expected = int(row['total'])
            print(f'D({n}) = {expected}', flush=True)
        if int(row['n']) != n or int(row['total']) != expected:
            raise ValueError(f'Несовпадение результата для {key}')
        run = len(rows) + 1
        if int(row.setdefault('run', run)) != run or run > runs:
            raise ValueError(f'Нарушена нумерация замеров для {key}')
        rows.append(row)

    if resume and raw.exists():
        with raw.open(newline='') as stream:
            for row in csv.DictReader(stream):
                record(row)

    if any(len(rows) < runs for rows in samples.values()):
        build()
        with raw.open('a' if resume else 'w', newline='', buffering=1) as stream:
            writer = csv.DictWriter(stream, fieldnames=[*FIELDS, 'run', 'total', 'time_ms', 'gpu_ms'])
            if stream.tell() == 0:
                writer.writeheader()
            for row in measure(n, samples, runs):
                record(row)
                writer.writerow(row)

    summary(result, samples, runs)
    print(raw)
    print(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('n', nargs='?', type=int, default=1_000_000_000, help='Число слагаемых (по умолчанию 1 000 000 000)')
    parser.add_argument('--quick', action='store_true', help='Пять замеров для шести конфигураций CPU и одной сетки Metal')
    parser.add_argument('--resume', action='store_true', help='Прочитать сохранённые замеры и выполнить только недостающие')
    args = parser.parse_args()
    if not 1 <= args.n <= 2_147_483_647:
        parser.error('N должно быть от 1 до 2 147 483 647.')
    experiment(args.n, args.quick, args.resume)


if __name__ == '__main__':
    main()
