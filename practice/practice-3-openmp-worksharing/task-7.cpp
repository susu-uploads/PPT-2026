#include <cstdio>
#include <iostream>
#include <omp.h>
#include <string>

int run(const std::string &schedule) {
    const int k = 4, n = 10;
    int chunk = 0;
    omp_sched_t kind = omp_sched_static;
    if (schedule == "static")
        kind = omp_sched_static;
    else if (schedule == "static,1") {
        kind = omp_sched_static;
        chunk = 1;
    } else if (schedule == "static,2") {
        kind = omp_sched_static;
        chunk = 2;
    } else if (schedule == "dynamic") {
        kind = omp_sched_dynamic;
        chunk = 1;
    } else if (schedule == "dynamic,2") {
        kind = omp_sched_dynamic;
        chunk = 2;
    } else if (schedule == "guided") {
        kind = omp_sched_guided;
        chunk = 1;
    } else if (schedule == "guided,2") {
        kind = omp_sched_guided;
        chunk = 2;
    }
    omp_set_dynamic(0);
    omp_set_schedule(kind, chunk);
    int sum = 0;
    #pragma omp parallel num_threads(k) reduction(+ : sum)
    {
        const int rank = omp_get_thread_num();
        #pragma omp for schedule(runtime)
        for (int i = 1; i <= n; ++i) {
            std::printf("[%d]: calculation of the iteration number %d.\n", rank, i);
            sum += i;
        }
        std::printf("[%d]: Sum = %d\n", rank, sum);
    }
    std::printf("Sum = %d\n", sum);
    return 0;
}

int main(int argc, char **argv) {
    std::string schedule;
    if (argc == 2) {
        schedule = argv[1];
    } else if (argc == 1) {
        std::cout << "Введите расписание (static, static,1, static,2, dynamic, dynamic,2, guided, guided,2): ";
        std::cin >> schedule;
    } else {
        std::cerr << "Использование: task-7 [schedule]\n";
        return 2;
    }
    return run(schedule);
}
