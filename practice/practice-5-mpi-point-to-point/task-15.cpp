#include <cstdio>
#include <mpi.h>

int run(int rank, int size) {

    int value = -1;
    const int next = (rank + 1) % size, previous = (rank - 1 + size) % size;
    MPI_Request requests[2];
    MPI_Isend(&rank, 1, MPI_INT, next, 0, MPI_COMM_WORLD, &requests[0]);
    MPI_Irecv(&value, 1, MPI_INT, previous, 0, MPI_COMM_WORLD, &requests[1]);
    MPI_Waitall(2, requests, MPI_STATUSES_IGNORE);
    std::printf("[%d]: receive message '%d'\n", rank, value);
    return 0;
}

int main(int argc, char **argv) {
    MPI_Init(&argc, &argv);
    int rank, size;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);
    const int result = run(rank, size);
    MPI_Finalize();
    return result;
}
