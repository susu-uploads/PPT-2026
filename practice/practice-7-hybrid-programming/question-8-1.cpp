#include <chrono>
#include <cstdio>
#include <iostream>
#include <string>

int run(long long n) {
    const double h = 1.0 / n;
    double total = 0;
    const auto start = std::chrono::steady_clock::now();
    for (long long i = 0; i < n; ++i) {
        const double x = (i + 0.5) * h;
        total += 4.0 / (1.0 + x * x);
    }
    const double elapsed = std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count();
    std::printf("pi = %.8f\nTime = %.12f\n", total * h, elapsed);
    return 0;
}

int main(int argc, char **argv) {
    if (argc != 1 && argc != 2) {
        std::cerr << "Нужен полный набор параметров question-8-1.\n";
        return 2;
    }
    long long n = 0;
    if (argc == 2) {
        n = std::stoll(argv[1]);
    } else {
        std::cout << "Введите N:\n";
        std::cin >> n;
    }
    return run(n);
}
