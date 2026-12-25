#include <filesystem>
#include <fstream>
#include <iostream>
namespace fs = std::filesystem;

fs::path place(const fs::path &p) {
    std::error_code ec;
    fs::path real = fs::canonical(p, ec);
    if (!ec) return real;
    if (ec != std::errc::no_such_file_or_directory) throw fs::filesystem_error("place", p, ec);
    fs::path name = p.filename();
    if (name.empty() || name == "." || name == "..") throw fs::filesystem_error("no name", p, ec);
    fs::path out = fs::canonical(p.parent_path()) / name;
    if (fs::symlink_status(out).type() != fs::file_type::not_found) throw fs::filesystem_error("something is there", p, ec);   // or it throws itself, when it cannot look
    return out;
}

int main(int, char **a) {
    std::ifstream in(a[2]);
    long i = 0;
    for (std::string s; std::getline(in, s); i++)
        try { std::string r = place(s).string(); std::cout << i << "\tO\t" << r << "\n"; }
        catch (const fs::filesystem_error &e) { std::cout << i << "\tE\t" << e.code().message() << "\n"; }
}
