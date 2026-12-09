#include <cstdio>
#include <mpi.h>
#include <vector>

int run(int rank, int size) {

    std::vector<int> values(size);
    std::vector<MPI_Request> requests(2 * (size - 1));
    int count = 0;
    for (int destination = 0; destination < size; ++destination) {
        if (destination != rank)
            MPI_Isend(&rank, 1, MPI_INT, destination, 0, MPI_COMM_WORLD, &requests[count++]);
    }
    for (int source = 0; source < size; ++source) {
        if (source != rank)
            MPI_Irecv(&values[source], 1, MPI_INT, source, 0, MPI_COMM_WORLD, &requests[count++]);
    }
    MPI_Waitall(count, requests.data(), MPI_STATUSES_IGNORE);
    for (int source = 0; source < size; ++source) {
        if (source != rank)
            std::printf("[%d]: receive message '%d' from %d\n", rank, values[source], source);
    }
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
