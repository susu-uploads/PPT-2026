#include <cstdio>
#include <iostream>
#include <omp.h>
#include <string>

int run(long long n, int k) {
    omp_set_dynamic(0);
    omp_set_num_threads(k);
    const double h = 1.0 / n;
    double total = 0;
    const double start = omp_get_wtime();
    #pragma omp parallel for reduction(+ : total) schedule(static)
    for (long long i = 0; i < n; ++i) {
        const double x = (i + 0.5) * h;
        total += 4.0 / (1.0 + x * x);
    }
    const double elapsed = omp_get_wtime() - start;
    std::printf("pi = %.8f\nTime = %.12f\n", total * h, elapsed);
    return 0;
}

int main(int argc, char **argv) {
    if (argc != 1 && argc != 3) {
        std::cerr << "Нужен полный набор параметров question-8-2.\n";
        return 2;
    }
    long long n = 0;
    int k = 0;
    if (argc == 3) {
        n = std::stoll(argv[1]);
        k = std::stoi(argv[2]);
    } else {
        std::cout << "Введите N:\n";
        std::cin >> n;
        std::cout << "Введите количество потоков:\n";
        std::cin >> k;
    }
    return run(n, k);
}
