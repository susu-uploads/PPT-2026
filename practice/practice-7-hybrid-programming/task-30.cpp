#include <cstdio>
#include <iostream>
#include <mpi.h>
#include <omp.h>

int main(int argc, char **argv) {
    int provided;
    MPI_Init_thread(&argc, &argv, MPI_THREAD_FUNNELED, &provided);
    if (provided < MPI_THREAD_FUNNELED) {
        std::cerr << "MPI не поддерживает MPI_THREAD_FUNNELED.\n";
        MPI_Abort(MPI_COMM_WORLD, 2);
    }
    int rank;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    omp_set_dynamic(0);
    #pragma omp parallel num_threads(2)
    {
        std::printf("Hello World! Process %d, thread %d\n", rank, omp_get_thread_num());
    }
    MPI_Finalize();
    return 0;
}
