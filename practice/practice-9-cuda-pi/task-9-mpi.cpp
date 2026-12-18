#include <cstdint>
#include <iomanip>
#include <iostream>
#include <mpi.h>
#include <string>

using namespace std;

int run(uint32_t n, int rank, int size) {
    MPI_Bcast(&n, 1, MPI_UINT32_T, 0, MPI_COMM_WORLD);
    uint64_t local = 0, total = 0;
    MPI_Barrier(MPI_COMM_WORLD);
    const double start = MPI_Wtime();

    for (uint32_t i = rank + 1; i <= n; i += size)
        local += n / i;
    MPI_Reduce(&local, &total, 1, MPI_UINT64_T, MPI_SUM, 0, MPI_COMM_WORLD);

    const double elapsed = MPI_Wtime() - start;
    double maximum;
    MPI_Reduce(&elapsed, &maximum, 1, MPI_DOUBLE, MPI_MAX, 0, MPI_COMM_WORLD);
    if (rank == 0) {
        cout << "MPI: " << size << '\n';
        cout << "D(" << n << ") = " << total << '\n';
        cout << "Time = " << fixed << setprecision(12) << maximum << '\n';
    }
    return 0;
}

int main(int argc, char **argv) {
    MPI_Init(&argc, &argv);
    int rank, size;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);
    if (argc != 1 && argc != 2) {
        if (rank == 0)
            cerr << "Запуск: mpirun -np процессы task-9-mpi N\n";
        MPI_Finalize();
        return 2;
    }
    uint32_t n = 0;
    if (rank == 0) {
        if (argc == 2) {
            n = static_cast<uint32_t>(stoul(argv[1]));
        } else {
            cout << "Введите N:\n";
            cin >> n;
        }
    }
    const int result = run(n, rank, size);
    MPI_Finalize();
    return result;
}
