# 2026/2027 Технологии параллельного программирования (очная)

## Parallel Programming Technologies

## Практические работы

Каждая практика соответствует одному заданию LMS. Практики №1–7 собираются через CMake. Для практики №8 подготовлен [проект Xcode](practice/practice-8-cuda-basics/PPTPractice8.xcodeproj/) на Swift и Metal. Проверка выполняется компиляцией и прямым запуском программ. Программы с параметрами принимают полный набор позиционных аргументов либо читают те же значения через stdin без аргументов запуска; получение параметров находится в main, выполнение — в run. Команды сборки и запуска приведены в отчётах.

| № | Практика | Отчёт |
|---|----------|-------|
| 1 | [Основы OpenMP](practice/practice-1-openmp-basics/) | [Отчёт](practice/practice-1-openmp-basics/REPORT.md) |
| 2 | [Области видимости данных OpenMP](practice/practice-2-openmp-data-sharing/) | [Отчёт](practice/practice-2-openmp-data-sharing/REPORT.md) |
| 3 | [Распределение работы OpenMP](practice/practice-3-openmp-worksharing/) | [Отчёт](practice/practice-3-openmp-worksharing/REPORT.md) |
| 4 | [Основы MPI](practice/practice-4-mpi-basics/) | [Отчёт](practice/practice-4-mpi-basics/REPORT.md) |
| 5 | [Обмены MPI «точка-точка»](practice/practice-5-mpi-point-to-point/) | [Отчёт](practice/practice-5-mpi-point-to-point/REPORT.md) |
| 6 | [Коллективные операции MPI](practice/practice-6-mpi-collectives/) | [Отчёт](practice/practice-6-mpi-collectives/REPORT.md) |
| 7 | [Гибридное программирование MPI + OpenMP](practice/practice-7-hybrid-programming/) | [Отчёт](practice/practice-7-hybrid-programming/REPORT.md) |
| 8 | [Основы CUDA](practice/practice-8-cuda-basics/) | [Отчёт по реализации на Swift и Metal](practice/practice-8-cuda-basics/REPORT.md) |
| 9 | [Вычисление π с CUDA](practice/practice-9-cuda-pi/) | — |
| 10 | [Сложение векторов с CUDA](practice/practice-10-cuda-vector-addition/) | — |
| 11* | [Вычисление π с OpenACC](practice/practice-11-openacc-pi/) | — |

Практики №9–11 пока содержат только условия заданий.

[Итоговая задача](practice/final-problem/TASK.md) находится отдельно от нумерованных практик; решение пока не добавлено.
