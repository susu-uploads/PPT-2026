#include <chrono>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <string>

using namespace std;
using namespace std::chrono;

int run(uint32_t n) {
    uint64_t total = 0;

    const auto start = steady_clock::now();
    for (uint32_t i = 1; i <= n; ++i)
        total += n / i;
    const duration<double> elapsed = steady_clock::now() - start;

    cout << "D(" << n << ") = " << total << '\n';
    cout << "Time = " << fixed << setprecision(12) << elapsed.count() << '\n';
    return 0;
}

int main(int argc, char **argv) {
    uint32_t n;
    if (argc == 2) {
        n = static_cast<uint32_t>(stoul(argv[1]));
    } else if (argc == 1) {
        cout << "Введите N:\n";
        cin >> n;
    } else {
        cerr << "Запуск: task-9-default-cpp N\n";
        return 2;
    }
    return run(n);
}
