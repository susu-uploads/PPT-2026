# Практическая работа №6

Бабушкин Михаил Вадимович. Технологии параллельного программирования.

## Реализация

Каждая часть задания реализована отдельной программой с собственной точкой входа, как варианты task-5-1 и task-5-2 в практике 2. Программы task-17-1 и task-17-2 считают буквы a..z, task-18-1 и task-18-2 вычисляют π, task-19-1 и task-19-2 умножают квадратные матрицы. Суффикс -1 обозначает исходный вариант с коллективной операцией, суффикс -2 — переписанный вариант с точечными обменами вместо указанной в задании операции. Переключателя способа обмена в программах нет.

В task-17-2 рассылка длины и строки выполняется через MPI_Send и MPI_Recv вместо MPI_Bcast. В task-18-2 точечными обменами заменены суммирование частичных результатов и служебное определение максимального времени; рассылка N через MPI_Bcast сохранена по указаниям к заданию 18. В task-19-2 точечными обменами заменены MPI_Scatter и MPI_Gather, а рассылка n и матрицы B через MPI_Bcast сохранена по указаниям к заданию 19. Поэтому обозначение «точечный вариант» относится к заменяемым операциям, а не ко всем вспомогательным вызовам MPI.

Для π используется метод средних прямоугольников:

π ≈ (1/N) ∑ᵢ₌₀ᴺ⁻¹ 4 / (1 + xᵢ²), где xᵢ = (i + 0,5) / N.

Именно эта формула приведена в задании 8 общей методички «Лабораторные работы.pdf», страница 8, на которое ссылается задание 18. В отдельных файлах практики 3 нумерация сокращена: номер 8 там относится к матрицам. Ссылка в практике 6 относится к исходной нумерации общей методички. Параметр N задаёт число слагаемых; указанное в общей методичке выражение «N знаков после запятой» не является гарантией точности результата. Оба варианта задания 18 используют одну формулу и одинаковое блочное распределение итераций.

Параметр benchmark=1 включает измерение времени, benchmark=0 оставляет только результат. Форматы позиционных аргументов:

- `task-17-1 n text benchmark` и `task-17-2 n text benchmark`;
- `task-18-1 N benchmark` и `task-18-2 N benchmark`;
- `task-19-1 n benchmark A... B...` и `task-19-2 n benchmark A... B...`.

Матрицы передаются построчно. Полный набор параметров передаётся позиционными аргументами. Без аргументов main запрашивает каждый независимый параметр отдельным приглашением и читает его через stdin; ввод выполняет только ранг 0. Числа преобразуются стандартными функциями, дополнительная валидация содержимого ввода не выполняется. Приглашения заканчиваются переводом строки, чтобы mpirun показывал их до ожидания ввода. Размер матриц n вводится отдельно; затем элементы каждой матрицы вводятся одним блоком построчно после своего приглашения.

Предполагается корректный ввод: n=1..100 и строка этой длины из a..z, N>0, размер матриц 1..10. Матрицы дополняются нулевыми строками до равного размера блоков. В примере задания 17 n=3 не соответствует строке rvtabc длины 6; для запусков используются согласованные значения.

Исходники находятся непосредственно в каталоге практики. Каждый независимый .cpp имеет собственную точку входа; вся практика собирается одной командой CMake и не зависит от соседних практик.

## ИСХОДНЫЙ КОД

### task-17-1.cpp

```cpp
#include <algorithm>
#include <cstdio>
#include <iostream>
#include <mpi.h>
#include <string>

int run(int n, const std::string &text, bool benchmark, int rank, int size) {
    char buffer[101] = {};
    if (rank == 0)
        std::copy(text.begin(), text.end(), buffer);
    MPI_Bcast(&n, 1, MPI_INT, 0, MPI_COMM_WORLD);
    const int repeats = benchmark ? 1000 : 1;
    int counts[26] = {};
    if (benchmark)
        MPI_Barrier(MPI_COMM_WORLD);
    const double start = MPI_Wtime();
    for (int repeat = 0; repeat < repeats; ++repeat) {
        MPI_Bcast(buffer, n, MPI_CHAR, 0, MPI_COMM_WORLD);
        std::fill(counts, counts + 26, 0);
        for (int letter = rank; letter < 26; letter += size)
            for (int i = 0; i < n; ++i)
                if (buffer[i] == 'a' + letter)
                    ++counts[letter];
    }

    if (benchmark) {
        const double elapsed = MPI_Wtime() - start;
        double maximum;
        MPI_Reduce(&elapsed, &maximum, 1, MPI_DOUBLE, MPI_MAX, 0, MPI_COMM_WORLD);
        if (rank == 0)
            std::printf("Time = %.12f\nRepetitions = %d\n", maximum / repeats, repeats);
    }

    for (int letter = rank; letter < 26; letter += size)
        if (counts[letter])
            std::printf("%c = %d\n", 'a' + letter, counts[letter]);
    return 0;
}

int main(int argc, char **argv) {
    MPI_Init(&argc, &argv);
    int rank, size;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);
    if (argc != 1 && argc != 4) {
        if (rank == 0)
            std::cerr << "Нужен полный набор параметров task-17-1.\n";
        MPI_Finalize();
        return 2;
    }
    int n = 0, benchmark = 0;
    std::string text;
    if (rank == 0) {
        if (argc == 4) {
            n = std::stoi(argv[1]);
            text = argv[2];
            benchmark = std::stoi(argv[3]);
        } else {
            std::cout << "Введите длину строки:\n";
            std::cin >> n;
            std::cout << "Введите строку:\n";
            std::cin >> text;
            std::cout << "Измерять время (0/1):\n";
            std::cin >> benchmark;
        }
    }
    MPI_Bcast(&benchmark, 1, MPI_INT, 0, MPI_COMM_WORLD);
    const int result = run(n, text, benchmark, rank, size);
    MPI_Finalize();
    return result;
}
```

### task-17-2.cpp

```cpp
#include <algorithm>
#include <cstdio>
#include <iostream>
#include <mpi.h>
#include <string>

int run(int n, const std::string &text, bool benchmark, int rank, int size) {
    char buffer[101] = {};
    if (rank == 0)
        std::copy(text.begin(), text.end(), buffer);
    if (rank == 0)
        for (int p = 1; p < size; ++p)
            MPI_Send(&n, 1, MPI_INT, p, 0, MPI_COMM_WORLD);
    else
        MPI_Recv(&n, 1, MPI_INT, 0, 0, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
    const int repeats = benchmark ? 1000 : 1;
    int counts[26] = {};
    if (benchmark)
        MPI_Barrier(MPI_COMM_WORLD);
    const double start = MPI_Wtime();
    for (int repeat = 0; repeat < repeats; ++repeat) {
        if (rank == 0)
            for (int p = 1; p < size; ++p)
                MPI_Send(buffer, n, MPI_CHAR, p, 1, MPI_COMM_WORLD);
        else
            MPI_Recv(buffer, n, MPI_CHAR, 0, 1, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
        std::fill(counts, counts + 26, 0);
        for (int letter = rank; letter < 26; letter += size)
            for (int i = 0; i < n; ++i)
                if (buffer[i] == 'a' + letter)
                    ++counts[letter];
    }

    if (benchmark) {
        const double elapsed = MPI_Wtime() - start;
        double maximum;
        MPI_Reduce(&elapsed, &maximum, 1, MPI_DOUBLE, MPI_MAX, 0, MPI_COMM_WORLD);
        if (rank == 0)
            std::printf("Time = %.12f\nRepetitions = %d\n", maximum / repeats, repeats);
    }

    for (int letter = rank; letter < 26; letter += size)
        if (counts[letter])
            std::printf("%c = %d\n", 'a' + letter, counts[letter]);
    return 0;
}

int main(int argc, char **argv) {
    MPI_Init(&argc, &argv);
    int rank, size;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);
    if (argc != 1 && argc != 4) {
        if (rank == 0)
            std::cerr << "Нужен полный набор параметров task-17-2.\n";
        MPI_Finalize();
        return 2;
    }
    int n = 0, benchmark = 0;
    std::string text;
    if (rank == 0) {
        if (argc == 4) {
            n = std::stoi(argv[1]);
            text = argv[2];
            benchmark = std::stoi(argv[3]);
        } else {
            std::cout << "Введите длину строки:\n";
            std::cin >> n;
            std::cout << "Введите строку:\n";
            std::cin >> text;
            std::cout << "Измерять время (0/1):\n";
            std::cin >> benchmark;
        }
    }
    if (rank == 0)
        for (int p = 1; p < size; ++p)
            MPI_Send(&benchmark, 1, MPI_INT, p, 2, MPI_COMM_WORLD);
    else
        MPI_Recv(&benchmark, 1, MPI_INT, 0, 2, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
    const int result = run(n, text, benchmark, rank, size);
    MPI_Finalize();
    return result;
}
```

### task-18-1.cpp

```cpp
#include <algorithm>
#include <cstdio>
#include <iostream>
#include <mpi.h>
#include <string>

int run(long long n, bool benchmark, int rank, int size) {
    MPI_Bcast(&n, 1, MPI_LONG_LONG_INT, 0, MPI_COMM_WORLD);
    const long long base = n / size, remainder = n % size;
    const long long begin = rank * base + std::min<long long>(rank, remainder);
    const long long end = begin + base + (rank < remainder);
    const int repeats = 1;
    if (benchmark)
        MPI_Barrier(MPI_COMM_WORLD);
    const double start = MPI_Wtime();
    double local = 0, total = 0;
    const double h = 1.0 / n;
    for (long long i = begin; i < end; ++i) {
        const double x = (i + 0.5) * h;
        local += 4.0 / (1.0 + x * x);
    }
    MPI_Reduce(&local, &total, 1, MPI_DOUBLE, MPI_SUM, 0, MPI_COMM_WORLD);

    if (benchmark) {
        const double elapsed = MPI_Wtime() - start;
        double maximum;
        MPI_Reduce(&elapsed, &maximum, 1, MPI_DOUBLE, MPI_MAX, 0, MPI_COMM_WORLD);
        if (rank == 0)
            std::printf("Time = %.12f\nRepetitions = %d\n", maximum / repeats, repeats);
    }

    if (rank == 0)
        std::printf("pi = %.8f\n", total * h);
    return 0;
}

int main(int argc, char **argv) {
    MPI_Init(&argc, &argv);
    int rank, size;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);
    if (argc != 1 && argc != 3) {
        if (rank == 0)
            std::cerr << "Нужен полный набор параметров task-18-1.\n";
        MPI_Finalize();
        return 2;
    }
    long long n = 0;
    int benchmark = 0;
    if (rank == 0) {
        if (argc == 3) {
            n = std::stoll(argv[1]);
            benchmark = std::stoi(argv[2]);
        } else {
            std::cout << "Введите N:\n";
            std::cin >> n;
            std::cout << "Измерять время (0/1):\n";
            std::cin >> benchmark;
        }
    }
    MPI_Bcast(&benchmark, 1, MPI_INT, 0, MPI_COMM_WORLD);
    const int result = run(n, benchmark, rank, size);
    MPI_Finalize();
    return result;
}
```

### task-18-2.cpp

```cpp
#include <algorithm>
#include <cstdio>
#include <iostream>
#include <mpi.h>
#include <string>

int run(long long n, bool benchmark, int rank, int size) {
    MPI_Bcast(&n, 1, MPI_LONG_LONG_INT, 0, MPI_COMM_WORLD);
    const long long base = n / size, remainder = n % size;
    const long long begin = rank * base + std::min<long long>(rank, remainder);
    const long long end = begin + base + (rank < remainder);
    const int repeats = 1;
    if (benchmark)
        MPI_Barrier(MPI_COMM_WORLD);
    const double start = MPI_Wtime();
    double local = 0, total = 0;
    const double h = 1.0 / n;
    for (long long i = begin; i < end; ++i) {
        const double x = (i + 0.5) * h;
        local += 4.0 / (1.0 + x * x);
    }
    if (rank == 0) {
        total = local;
        for (int p = 1; p < size; ++p) {
            double value;
            MPI_Recv(&value, 1, MPI_DOUBLE, p, 1, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
            total += value;
        }
    } else
        MPI_Send(&local, 1, MPI_DOUBLE, 0, 1, MPI_COMM_WORLD);

    if (benchmark) {
        const double elapsed = MPI_Wtime() - start;
        double maximum = elapsed;
        if (rank == 0) {
            for (int p = 1; p < size; ++p) {
                double value;
                MPI_Recv(&value, 1, MPI_DOUBLE, p, 2, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
                maximum = std::max(maximum, value);
            }
        } else
            MPI_Send(&elapsed, 1, MPI_DOUBLE, 0, 2, MPI_COMM_WORLD);
        if (rank == 0)
            std::printf("Time = %.12f\nRepetitions = %d\n", maximum / repeats, repeats);
    }

    if (rank == 0)
        std::printf("pi = %.8f\n", total * h);
    return 0;
}

int main(int argc, char **argv) {
    MPI_Init(&argc, &argv);
    int rank, size;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);
    if (argc != 1 && argc != 3) {
        if (rank == 0)
            std::cerr << "Нужен полный набор параметров task-18-2.\n";
        MPI_Finalize();
        return 2;
    }
    long long n = 0;
    int benchmark = 0;
    if (rank == 0) {
        if (argc == 3) {
            n = std::stoll(argv[1]);
            benchmark = std::stoi(argv[2]);
        } else {
            std::cout << "Введите N:\n";
            std::cin >> n;
            std::cout << "Измерять время (0/1):\n";
            std::cin >> benchmark;
        }
    }
    MPI_Bcast(&benchmark, 1, MPI_INT, 0, MPI_COMM_WORLD);
    const int result = run(n, benchmark, rank, size);
    MPI_Finalize();
    return result;
}
```

### task-19-1.cpp

```cpp
#include <algorithm>
#include <cstdio>
#include <iostream>
#include <mpi.h>
#include <string>
#include <vector>

int run(int n, std::vector<double> &a, std::vector<double> &b, bool benchmark, int rank, int size) {
    MPI_Bcast(&n, 1, MPI_INT, 0, MPI_COMM_WORLD);
    const int rows = (n + size - 1) / size, count = rows * n;
    a.resize(count * size);
    b.resize(n * n);
    std::vector<double> c(count * size), local_a(count), local_c(count);
    const int repeats = benchmark ? 1000 : 1;
    if (benchmark)
        MPI_Barrier(MPI_COMM_WORLD);
    const double start = MPI_Wtime();
    for (int repeat = 0; repeat < repeats; ++repeat) {
        MPI_Scatter(a.data(), count, MPI_DOUBLE, local_a.data(), count, MPI_DOUBLE, 0, MPI_COMM_WORLD);
        MPI_Bcast(b.data(), n * n, MPI_DOUBLE, 0, MPI_COMM_WORLD);
        for (int i = 0; i < rows; ++i)
            for (int j = 0; j < n; ++j) {
                double sum = 0;
                for (int k = 0; k < n; ++k)
                    sum += local_a[i * n + k] * b[k * n + j];
                local_c[i * n + j] = sum;
            }
        MPI_Gather(local_c.data(), count, MPI_DOUBLE, c.data(), count, MPI_DOUBLE, 0, MPI_COMM_WORLD);
    }

    if (benchmark) {
        const double elapsed = MPI_Wtime() - start;
        double maximum;
        MPI_Reduce(&elapsed, &maximum, 1, MPI_DOUBLE, MPI_MAX, 0, MPI_COMM_WORLD);
        if (rank == 0)
            std::printf("Time = %.12f\nRepetitions = %d\n", maximum / repeats, repeats);
    }

    if (rank == 0)
        for (int i = 0; i < n; ++i)
            for (int j = 0; j < n; ++j)
                std::printf("%.2f%c", c[i * n + j], j + 1 == n ? '\n' : ' ');
    return 0;
}

int main(int argc, char **argv) {
    MPI_Init(&argc, &argv);
    int rank, size;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);
    int n = 0, benchmark = 0, status = 0;
    std::vector<double> a, b;
    if (rank == 0) {
        if (argc > 1) {
            n = std::stoi(argv[1]);
            if (argc != 3 + 2 * n * n) {
                std::cerr << "Использование: task-19-1 [n benchmark A... B...]\n";
                status = 2;
            } else {
                benchmark = std::stoi(argv[2]);
            }
        } else {
            std::cout << "Введите размер n:\n";
            std::cin >> n;
            std::cout << "Измерять время (0/1):\n";
            std::cin >> benchmark;
        }
        if (status == 0) {
            a.resize(n * n);
            b.resize(n * n);
            if (argc > 1) {
                for (int i = 0; i < n * n; ++i)
                    a[i] = std::stod(argv[3 + i]);
                for (int i = 0; i < n * n; ++i)
                    b[i] = std::stod(argv[3 + n * n + i]);
            } else {
                std::cout << "Введите элементы матрицы A построчно:\n";
                for (double &value : a)
                    std::cin >> value;
                std::cout << "Введите элементы матрицы B построчно:\n";
                for (double &value : b)
                    std::cin >> value;
            }
        }
    }
    MPI_Bcast(&status, 1, MPI_INT, 0, MPI_COMM_WORLD);
    if (status != 0) {
        MPI_Finalize();
        return status;
    }
    MPI_Bcast(&benchmark, 1, MPI_INT, 0, MPI_COMM_WORLD);
    const int result = run(n, a, b, benchmark, rank, size);
    MPI_Finalize();
    return result;
}
```

### task-19-2.cpp

```cpp
#include <algorithm>
#include <cstdio>
#include <iostream>
#include <mpi.h>
#include <string>
#include <vector>

int run(int n, std::vector<double> &a, std::vector<double> &b, bool benchmark, int rank, int size) {
    MPI_Bcast(&n, 1, MPI_INT, 0, MPI_COMM_WORLD);
    const int rows = (n + size - 1) / size, count = rows * n;
    a.resize(count * size);
    b.resize(n * n);
    std::vector<double> c(count * size), local_a(count), local_c(count);
    const int repeats = benchmark ? 1000 : 1;
    if (benchmark)
        MPI_Barrier(MPI_COMM_WORLD);
    const double start = MPI_Wtime();
    for (int repeat = 0; repeat < repeats; ++repeat) {
        if (rank == 0) {
            std::copy_n(a.begin(), count, local_a.begin());
            for (int p = 1; p < size; ++p)
                MPI_Send(a.data() + p * count, count, MPI_DOUBLE, p, 1, MPI_COMM_WORLD);
        } else
            MPI_Recv(local_a.data(), count, MPI_DOUBLE, 0, 1, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
        MPI_Bcast(b.data(), n * n, MPI_DOUBLE, 0, MPI_COMM_WORLD);
        for (int i = 0; i < rows; ++i)
            for (int j = 0; j < n; ++j) {
                double sum = 0;
                for (int k = 0; k < n; ++k)
                    sum += local_a[i * n + k] * b[k * n + j];
                local_c[i * n + j] = sum;
            }
        if (rank == 0) {
            std::copy(local_c.begin(), local_c.end(), c.begin());
            for (int p = 1; p < size; ++p)
                MPI_Recv(c.data() + p * count, count, MPI_DOUBLE, p, 3, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
        } else
            MPI_Send(local_c.data(), count, MPI_DOUBLE, 0, 3, MPI_COMM_WORLD);
    }

    if (benchmark) {
        const double elapsed = MPI_Wtime() - start;
        double maximum;
        MPI_Reduce(&elapsed, &maximum, 1, MPI_DOUBLE, MPI_MAX, 0, MPI_COMM_WORLD);
        if (rank == 0)
            std::printf("Time = %.12f\nRepetitions = %d\n", maximum / repeats, repeats);
    }

    if (rank == 0)
        for (int i = 0; i < n; ++i)
            for (int j = 0; j < n; ++j)
                std::printf("%.2f%c", c[i * n + j], j + 1 == n ? '\n' : ' ');
    return 0;
}

int main(int argc, char **argv) {
    MPI_Init(&argc, &argv);
    int rank, size;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);
    int n = 0, benchmark = 0, status = 0;
    std::vector<double> a, b;
    if (rank == 0) {
        if (argc > 1) {
            n = std::stoi(argv[1]);
            if (argc != 3 + 2 * n * n) {
                std::cerr << "Использование: task-19-2 [n benchmark A... B...]\n";
                status = 2;
            } else {
                benchmark = std::stoi(argv[2]);
            }
        } else {
            std::cout << "Введите размер n:\n";
            std::cin >> n;
            std::cout << "Измерять время (0/1):\n";
            std::cin >> benchmark;
        }
        if (status == 0) {
            a.resize(n * n);
            b.resize(n * n);
            if (argc > 1) {
                for (int i = 0; i < n * n; ++i)
                    a[i] = std::stod(argv[3 + i]);
                for (int i = 0; i < n * n; ++i)
                    b[i] = std::stod(argv[3 + n * n + i]);
            } else {
                std::cout << "Введите элементы матрицы A построчно:\n";
                for (double &value : a)
                    std::cin >> value;
                std::cout << "Введите элементы матрицы B построчно:\n";
                for (double &value : b)
                    std::cin >> value;
            }
        }
    }
    MPI_Bcast(&status, 1, MPI_INT, 0, MPI_COMM_WORLD);
    if (status != 0) {
        MPI_Finalize();
        return status;
    }
    MPI_Bcast(&benchmark, 1, MPI_INT, 0, MPI_COMM_WORLD);
    const int result = run(n, a, b, benchmark, rank, size);
    MPI_Finalize();
    return result;
}
```

## Среда и сборка

Apple M4 Max; 14 физических и логических CPU-ядер, 36 GiB RAM; macOS 27.2.1, ARM64.

```text
cmake 4.4.4
libomp 23.1.4
llvm 23.1.4
open-mpi 5.0.11
```

Команды выполняются из каталога этой практики. Первоначальная установка зависимостей:

```bash
brew install llvm libomp open-mpi cmake
```

```bash
cmake -S . -B .cache/build -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_CXX_COMPILER="$(brew --prefix llvm)/bin/clang++"
cmake --build .cache/build -j 4
```

MPI-программы запускаются через `mpirun --bind-to none -np P`. Порядок строк от разных процессов не фиксируется.

## Проверка

Практика проверяется компиляцией и прямыми запусками бинарей без тестовых файлов и фреймворка. Проверяются результаты вычислений и состав сообщений; порядок строк между потоками и процессами не фиксируется. Проверяются все варианты запуска через CLI и stdin, нечётное распределение работы и пустые диапазоны. MPI-программы запускаются с 1, 2 и 4 процессами. Проверяются частоты букв, π, матрицы и оба способа обмена. Выполнены 84 прямых запуска: 66 проверок CLI, 6 проверок stdin, 6 проверок режима benchmark и 6 проверок завершения при неполном наборе аргументов. Дополнительно проверены шесть запусков через stdin на точных данных для скриншотов. Новые замеры содержат шесть серий: по одному прогреву и двадцать измерений, всего 126 запусков.

## Эксперименты

### Ввод для скриншотов

Каждая из шести программ запускается без аргументов приложения через `mpirun --bind-to none -np 4 .cache/build/ИМЯ_ПРОГРАММЫ`. Значения вводятся в консоли по приглашениям. Дополнительный параметр benchmark оставлен по принятому решению.

| Программы | Значения в порядке ввода |
|---|---|
| task-17-1, task-17-2 | `26`, `abcdefghijklmnopqrstuvwxyz`, `1` |
| task-18-1, task-18-2 | `1000000000`, `1` |
| task-19-1, task-19-2 | `2`, `1`, затем A: `1 3 4 8`, B: `5 4 3 0` |

В строке присутствуют все 26 строчных букв английского алфавита по одному разу. Верхний регистр не используется: условие задания 17 разрешает только строчные буквы. Результат задания 18 — `pi = 3.14159265`; результат задания 19 — строки `14.00 4.00` и `44.00 16.00`. При benchmark=1 выводятся Time и Repetitions. Порядок сообщений разных MPI-процессов не фиксируется.

В DOCX на основе отчёта Чашина оставлены шесть подписанных мест для пользовательских скриншотов. Контрольные вопросы и ответы в DOCX сохранены без изменений.

### Сравнение коллективных и точечных обменов

Для каждой программы выполнены один прогревочный запуск и 20 измеряемых запусков на четырёх MPI-процессах. В таблице приведено среднее арифметическое времени одного выполнения. Для строки и матриц каждый запуск содержит 1000 внутренних повторов; суммарное время делится на 1000. Для π каждый запуск выполняет один расчёт.

Время измеряется через MPI_Wtime; берётся максимум времени процессов. Запуск MPI-процессов, ввод, вывод и первоначальная рассылка размеров исключены. Внутри измеряемого участка находятся передача данных, вычисление и сбор результата. Служебное определение максимального времени находится за пределами измеряемого участка. В task-18-2 оно выполнено через MPI_Send и MPI_Recv. Рассылка N в обоих вариантах задания 18, а также рассылка n и B в обоих вариантах задания 19 остаются коллективными: заменены только операции, указанные в методичке.

Повторение: `python3 benchmark.py`. Все 120 отдельных значений, средние и параметры сохраняются в `.cache/measurements.json`. В DOCX приведены все 20 измерений каждой версии; таблица задания 17 выражена в миллисекундах, остальные таблицы — в секундах.

| Данные | P | Коллективные, с | Точечные, с |
|---|---:|---:|---:|
| строка, n=26 | 4 | 0.000003983550 | 0.000004731150 |
| pi, N=1000000000 | 4 | 0.150412050000 | 0.149086750000 |
| матрица, n=2 | 4 | 0.000005297250 | 0.000004941000 |

Дата измерений: 2026-12-09T15:47:06.128631+05:00. Строка — `abcdefghijklmnopqrstuvwxyz`. Матрицы A и B имеют размер 2×2 и совпадают с демонстрационным примером. Измерения выполнены на одном компьютере Apple M4 Max под macOS 27.2.1, Open MPI 5.0.11, сборка Release. Различия времени зависят от накладных расходов, фоновой нагрузки и планировщика; эти результаты не доказывают сетевую масштабируемость.

## Контрольные вопросы

### 1. В чем отличие широковещательной коммуникации от коммуникации "точка-точка"?

Точечный обмен связывает конкретного отправителя и получателя. Широковещательная операция задаётся всей группой коммуникатора: все участники вызывают Bcast с согласованными параметрами, а данные берутся у root. Реализация может использовать более сложную схему пересылок, чем последовательные посылки от корня.

### 2. Опишите назначение и параметры функции MPI_Bcast.

MPI_Bcast(buffer, count, datatype, root, comm) распространяет count элементов от root всем участникам comm. У корня buffer содержит исходные данные, у остальных — принимает их. В task-17-1 отдельно сообщается длина строки, затем передаётся ровно n символов; task-17-2 выполняет те же передачи точечными обменами.

### 3. Опишите назначение и параметры функции MPI_Reduce. Какие агрегирующие операции могут использоваться в функции MPI_Reduce? В чем отличие работы этой функции в корневом процессе и в остальных процессах коммуникатора?

MPI_Reduce(sendbuf, recvbuf, count, datatype, op, root, comm) объединяет элементы буферов всех процессов. Примеры операций: MPI_SUM, MPI_PROD, MPI_MIN, MPI_MAX и логические операции для подходящих типов. Итоговый recvbuf значим у root; остальные вносят свой sendbuf. В task-18-1 суммируются частичные интегральные суммы; task-18-2 собирает их на нулевом процессе через MPI_Send и MPI_Recv.

### 4. Опишите назначение и параметры функций MPI_Scatter и MPI_Gather.

MPI_Scatter раздаёт равные блоки корневого sendbuf процессам, MPI_Gather собирает равные блоки обратно в порядке рангов. В task-19-1 строки A распределяются через Scatter, B целиком рассылается через Bcast, строки C собираются через Gather. В task-19-2 Scatter и Gather заменены точечными обменами, Bcast сохранён. Передаваемый блок содержит rows*n элементов MPI_DOUBLE.

### 5. Можно ли с помощью этих функций рассылать/собирать динамически выделенные двумерные массивы (матрицы)? Можно ли использовать эти функции, если количество данных не кратно количеству нитей?

Динамическая память подходит, если передаваемые элементы расположены непрерывно; vector<double> это обеспечивает. Массив указателей на отдельно выделенные строки не является одним непрерывным буфером. При некратном объёме подходят Scatterv/Gatherv или дополнение. Здесь A дополняется нулевыми строками до ceil(n/P)*P; после Gather выводятся только исходные n строк. Работают также P>n и пустые полезные диапазоны.

## Вывод

Коллективные и точечные варианты дали одинаковые частоты букв, π и произведения матриц. Проверены длина 100, некратные блоки, P>n и согласованное завершение при ошибках. На малых данных коммуникационные расходы могут превосходить вычисления; конкретное сравнение времени приведено в таблице.

## Источники

- [Лабораторная работа №6.pdf](<Лабораторная работа №6.pdf>).
- [Общая методичка «Лабораторные работы.pdf»](<../../lecture/lecture-14-laboratory-work/Лабораторные работы.pdf>), задание 8, страница 8: формула вычисления π. Формула приведена выше; для сборки и запуска этот файл не требуется.
- [Типовые контрольные вопросы №6.docx](<Типовые контрольные вопросы №6.docx>): исходные контрольные вопросы.
- [Спецификации OpenMP](https://www.openmp.org/specifications/) и [документация Open MPI](https://docs.open-mpi.org/en/v5.0.x/). Ответы учитывают используемую среду macOS.
