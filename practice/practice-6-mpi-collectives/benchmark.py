"""Один прогрев и двадцать измерений; результат сохраняется в .cache/measurements.json."""
from datetime import datetime
import json
import math
import os
from pathlib import Path
import re
import statistics
import subprocess

BASE=Path(__file__).resolve().parent
BUILD=BASE/'.cache/build'
rows=[]

def measure(command,threads=1):
    """Проверить результат каждого запуска и вернуть двадцать внутренних измерений времени."""
    samples=[]
    for attempt in range(21):
        env=dict(os.environ,OMP_NUM_THREADS=str(threads),OMP_DYNAMIC='FALSE',OMP_PROC_BIND='FALSE')
        result=subprocess.run(command,stdin=subprocess.DEVNULL,text=True,capture_output=True,env=env,timeout=120)
        if result.returncode: raise RuntimeError(result.stderr)
        pi=re.search(r'pi = ([0-9.]+)',result.stdout)
        if pi and abs(float(pi[1])-math.pi)>=1e-8: raise AssertionError(result.stdout)
        value=float(re.search(r'Time = ([0-9.]+)',result.stdout)[1])
        if not value>0: raise AssertionError(result.stdout)
        if attempt: samples.append(value)
    return samples

def save():
    """Сохранить исходные измерения, из которых вычисляются таблицы отчёта."""
    path=BASE/'.cache/measurements.json'
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps({'measured_at':datetime.now().astimezone().isoformat(),
        'warmups':1,'measured_runs':20,'rows':rows},ensure_ascii=False,indent=2)+'\n')

word='abcdefghijklmnopqrstuvwxyz'
matrix='2\n1 3 4 8 5 4 3 0\n'
cases=[(17,'26\n'+word+'\n','строка, n=26'),
       (18,'1000000000\n','pi, N=1000000000'),
       (19,matrix,'матрица, n=2')]
for task,data,label in cases:
    for p in [4]:
        for point in [False,True]:
            parameters=data.split()
            repetitions=1 if task==18 else 1000
            if task==17:
                arguments=[*parameters,str(repetitions)]
            else:
                arguments=[parameters[0],str(repetitions),*parameters[1:]]
            command=['mpirun','--bind-to','none','-np',str(p),str(BUILD/f'task-{task}-{2 if point else 1}'),*arguments]
            samples=measure(command)
            row={'task':task,'case':label,'processes':p,
                 'mode':'point-to-point' if point else 'collective',
                 'seconds':samples,'mean':statistics.mean(samples),
                 'input':parameters,'repetitions':repetitions}
            rows.append(row)
            print(label,p,row['mode'],f"{row['mean']:.9f}",flush=True)
            save()
