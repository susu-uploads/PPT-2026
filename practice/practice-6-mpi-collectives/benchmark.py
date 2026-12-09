"""Один прогрев и двадцать измерений; результат сохраняется в .cache/measurements.json."""
from datetime import datetime
import json
import math
import os
from pathlib import Path
import re
import statistics
import subprocess
import sys

BASE=Path(__file__).resolve().parent
BUILD=BASE/'.cache/build'
selected={int(value) for value in sys.argv[1:]} if len(sys.argv)>1 else {17,18,19}
path=BASE/'.cache/measurements.json'
rows=json.loads(path.read_text())['rows'] if selected!={17,18,19} and path.exists() else []

def measure(command,threads=1,input_data=None,matrix_expected=None):
    """Проверить результат каждого запуска и вернуть двадцать внутренних измерений времени."""
    samples=[]
    for attempt in range(21):
        env=dict(os.environ,OMP_NUM_THREADS=str(threads),OMP_DYNAMIC='FALSE',OMP_PROC_BIND='FALSE')
        source={'input':input_data} if input_data is not None else {'stdin':subprocess.DEVNULL}
        result=subprocess.run(command,**source,text=True,capture_output=True,env=env,timeout=120)
        if result.returncode: raise RuntimeError(result.stderr)
        pi=re.search(r'pi = ([0-9.]+)',result.stdout)
        if pi and abs(float(pi[1])-math.pi)>=1e-8: raise AssertionError(result.stdout)
        match=re.search(r'Time = ([0-9.]+)',result.stdout)
        value=float(match[1])
        if not value>0: raise AssertionError(result.stdout)
        if matrix_expected is not None:
            values=result.stdout[match.end():].split()
            if len(values)!=1024*1024: raise AssertionError('Неверный размер результата матричного умножения')
            if any(value!=matrix_expected[(i//1024)%10][(i%1024)%11] for i,value in enumerate(values)):
                raise AssertionError('Результат матричного умножения не совпал с независимым расчётом')
        if attempt: samples.append(value)
    return samples

def save():
    """Сохранить исходные измерения, из которых вычисляются таблицы отчёта."""
    path=BASE/'.cache/measurements.json'
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps({'measured_at':datetime.now().astimezone().isoformat(),
        'warmups':1,'measured_runs':20,'rows':rows},ensure_ascii=False,indent=2)+'\n')

word='abcdefghijklmnopqrstuvwxyz'
matrix=None
matrix_expected=None
if 19 in selected:
    n=1024
    matrix=f'{n}\n'+'\n'.join(' '.join(str((i+j)%10+1) for j in range(n)) for i in range(n))+'\n'
    matrix+='\n'.join(' '.join(str((3*i+7*j)%11+1) for j in range(n)) for i in range(n))+'\n'
    # Результат периодичен по строкам и столбцам; проверяются все элементы C.
    matrix_expected=[[f'{sum(((i+k)%10+1)*((3*k+7*j)%11+1) for k in range(n)):.2f}' for j in range(11)] for i in range(10)]
cases=[(17,'26\n'+word+'\n','строка, n=26'),
       (18,'1000000000\n','pi, N=1000000000'),
       (19,matrix,'матрица, n=1024')]
for task,data,label in cases:
    if task not in selected: continue
    rows=[row for row in rows if row['task']!=task]
    for p in [8 if task==19 else 4]:
        for point in [False,True]:
            parameters=['1024'] if task==19 else data.split()
            repetitions=1000 if task==17 else 1
            if task==17:
                arguments=[*parameters,str(repetitions)]
            elif task==19:
                arguments=[]
            else:
                arguments=[parameters[0],str(repetitions),*parameters[1:]]
            command=['mpirun','--bind-to','none','-np',str(p),str(BUILD/f'task-{task}-{2 if point else 1}'),*arguments]
            samples=measure(command,input_data=data if task==19 else None,matrix_expected=matrix_expected if task==19 else None)
            row={'task':task,'case':label,'processes':p,
                 'mode':'point-to-point' if point else 'collective',
                 'seconds':samples,'mean':statistics.mean(samples),
                 'input':parameters,'repetitions':repetitions}
            if task==19:
                row['matrix_a']='(i + j) % 10 + 1'
                row['matrix_b']='(3 * i + 7 * j) % 11 + 1'
                row['measured_at']=datetime.now().astimezone().isoformat()
            rows.append(row)
            print(label,p,row['mode'],f"{row['mean']:.9f}",flush=True)
            save()
