#include <filesystem>
#include <fstream>
#include <functional>
#include <iostream>
#include <map>
namespace fs = std::filesystem;
int main(int, char **a) {
    std::map<std::string, std::function<fs::path(const fs::path &)>> all{
        {"lexically_normal", [](const fs::path &p) { return p.lexically_normal(); }},
        {"canonical", [](const fs::path &p) { return fs::canonical(p); }},
        {"weakly_canonical", [](const fs::path &p) { return fs::weakly_canonical(p); }}};
    auto f = all.at(a[1]);
    std::ifstream in(a[2]);
    long start = std::stol(a[3]), i = 0;
    for (std::string s; std::getline(in, s); i++) {
        if (i < start) continue;
        try {
            std::string r = f(s).string();
            std::cout << i << "\tO\t" << r << std::endl;
        } catch (const fs::filesystem_error &e) {
            std::cout << i << "\tE\t" << e.code().message() << std::endl;
        }
    }
}
