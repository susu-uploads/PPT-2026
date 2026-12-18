#include <cstdint>
#include <iomanip>
#include <iostream>
#include <mpi.h>
#include <omp.h>
#include <string>

using namespace std;

int run(uint32_t n, int threads, int rank, int size) {
    MPI_Bcast(&n, 1, MPI_UINT32_T, 0, MPI_COMM_WORLD);
    MPI_Bcast(&threads, 1, MPI_INT, 0, MPI_COMM_WORLD);
    omp_set_dynamic(0);
    omp_set_num_threads(threads);
    uint64_t local = 0, total = 0;
    MPI_Barrier(MPI_COMM_WORLD);
    const double start = MPI_Wtime();

    #pragma omp parallel for reduction(+ : local) schedule(static)
    for (uint32_t i = rank + 1; i <= n; i += size)
        local += n / i;
    MPI_Reduce(&local, &total, 1, MPI_UINT64_T, MPI_SUM, 0, MPI_COMM_WORLD);

    const double elapsed = MPI_Wtime() - start;
    double maximum;
    MPI_Reduce(&elapsed, &maximum, 1, MPI_DOUBLE, MPI_MAX, 0, MPI_COMM_WORLD);
    if (rank == 0) {
        cout << "MPI: " << size << ", OpenMP: " << threads << '\n';
        cout << "D(" << n << ") = " << total << '\n';
        cout << "Time = " << fixed << setprecision(12) << maximum << '\n';
    }
    return 0;
}

int main(int argc, char **argv) {
    int provided;
    MPI_Init_thread(&argc, &argv, MPI_THREAD_FUNNELED, &provided);
    if (provided < MPI_THREAD_FUNNELED)
        MPI_Abort(MPI_COMM_WORLD, 2);
    int rank, size;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);
    if (argc != 1 && argc != 3) {
        if (rank == 0)
            cerr << "Запуск: mpirun -np процессы task-9-mpi-openmp N потоки\n";
        MPI_Finalize();
        return 2;
    }
    uint32_t n = 0;
    int threads = 0;
    if (rank == 0) {
        if (argc == 3) {
            n = static_cast<uint32_t>(stoul(argv[1]));
            threads = stoi(argv[2]);
        } else {
            cout << "Введите N:\n";
            cin >> n;
            cout << "Введите количество потоков на процесс:\n";
            cin >> threads;
        }
    }
    const int result = run(n, threads, rank, size);
    MPI_Finalize();
    return result;
}
