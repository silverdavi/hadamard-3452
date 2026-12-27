// Direct dot products over the integers. No construction data required.
// Compile with c++ -O3 -std=c++17 verify_dense.cpp -o verify_dense
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
constexpr int n = 3452;
alignas(64) static int16_t a[n][n];
int main(int argc, char **argv) {
    std::ifstream in(argc > 1 ? argv[1] : "H3452.txt");
    std::string row;
    for (int i = 0; i < n; ++i) {
        if (!std::getline(in, row) || row.size() != n) {
            std::cerr << "Incorrect length or missing row " << i << '\n';
            return 1;
        }
        for (int j = 0; j < n; ++j) {
            if (row[j] != '+' && row[j] != '-') {
                std::cerr << "Invalid sign at " << i << ", " << j << '\n';
                return 1;
            }
            a[i][j] = row[j] == '+' ? 1 : -1;
        }
    }
    if (std::getline(in, row)) return 1;
    for (int pass = 0; pass < 2; ++pass) {
        for (int i = 0; i < n; ++i)
            for (int j = 0; j <= i; ++j) {
                int32_t value = 0;
                for (int k = 0; k < n; ++k)
                    value += a[i][k] * a[j][k];
                if (value != (i == j ? n : 0)) {
                    std::cerr << "Mismatch at " << i << ", " << j << '\n';
                    return 1;
                }
            }
        std::cout << (pass ? "H^T H" : "H H^T") << " = 3452 I, exact integer check passed." << std::endl;
        if (!pass)
            for (int i = 0; i < n; ++i)
                for (int j = 0; j < i; ++j) std::swap(a[i][j], a[j][i]);
    }
}
