#include <cstdint>
#include <iomanip>
#include <iostream>
#include <omp.h>
#include <string>

using namespace std;

int run(uint32_t n, int threads) {
    omp_set_dynamic(0);
    omp_set_num_threads(threads);
    uint64_t total = 0;

    const double start = omp_get_wtime();
    #pragma omp parallel for reduction(+ : total) schedule(static)
    for (uint32_t i = 1; i <= n; ++i)
        total += n / i;
    const double elapsed = omp_get_wtime() - start;

    cout << "OpenMP: " << threads << '\n';
    cout << "D(" << n << ") = " << total << '\n';
    cout << "Time = " << fixed << setprecision(12) << elapsed << '\n';
    return 0;
}

int main(int argc, char **argv) {
    uint32_t n;
    int threads;
    if (argc == 3) {
        n = static_cast<uint32_t>(stoul(argv[1]));
        threads = stoi(argv[2]);
    } else if (argc == 1) {
        cout << "Введите N:\n";
        cin >> n;
        cout << "Введите количество потоков:\n";
        cin >> threads;
    } else {
        cerr << "Запуск: task-9-openmp N потоки\n";
        return 2;
    }
    return run(n, threads);
}
