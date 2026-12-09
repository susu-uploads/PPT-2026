#include <algorithm>
#include <cstdio>
#include <iostream>
#include <mpi.h>
#include <string>

int run(long long n, int repetitions, int rank, int size) {
    MPI_Bcast(&n, 1, MPI_LONG_LONG_INT, 0, MPI_COMM_WORLD);
    const long long base = n / size, remainder = n % size;
    const long long begin = rank * base + std::min<long long>(rank, remainder);
    const long long end = begin + base + (rank < remainder);
    MPI_Barrier(MPI_COMM_WORLD);
    const double start = MPI_Wtime();
    double local = 0, total = 0;
    const double h = 1.0 / n;
    for (int repeat = 0; repeat < repetitions; ++repeat) {
        local = 0;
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
    }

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
        std::printf("Time = %.12f\n", maximum / repetitions);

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
    int repetitions = 1;
    if (rank == 0) {
        if (argc == 3) {
            n = std::stoll(argv[1]);
            repetitions = std::stoi(argv[2]);
        } else {
            std::cout << "Введите N:\n";
            std::cin >> n;
        }
    }
    MPI_Bcast(&repetitions, 1, MPI_INT, 0, MPI_COMM_WORLD);
    const int result = run(n, repetitions, rank, size);
    MPI_Finalize();
    return result;
}
