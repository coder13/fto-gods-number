#include <algorithm>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

namespace {

std::string arg_value(int argc, char** argv, const std::string& key, const std::string& fallback = "") {
    for (int i = 1; i + 1 < argc; ++i) {
        if (argv[i] == key) return argv[i + 1];
    }
    return fallback;
}

bool has_arg(int argc, char** argv, const std::string& key) {
    for (int i = 1; i < argc; ++i) {
        if (argv[i] == key) return true;
    }
    return false;
}

void print_usage() {
    std::cout
        << "fto_extract_cases --input data\\candidates\\batch.jsonl --out tests\\cases\\known_hard_batch.txt\n"
        << "                  [--kind lower|exact|both]\n\n"
        << "Extracts verifier-ready case lines from candidate reports.\n";
}

std::string json_unescape(const std::string& value) {
    std::string out;
    out.reserve(value.size());
    for (size_t i = 0; i < value.size(); ++i) {
        char ch = value[i];
        if (ch != '\\' || i + 1 >= value.size()) {
            out.push_back(ch);
            continue;
        }
        const char esc = value[++i];
        switch (esc) {
        case '\\': out.push_back('\\'); break;
        case '"': out.push_back('"'); break;
        case 'n': out.push_back('\n'); break;
        case 'r': out.push_back('\r'); break;
        case 't': out.push_back('\t'); break;
        default: out.push_back(esc); break;
        }
    }
    return out;
}

std::string extract_quoted_value(const std::string& line, const std::string& key) {
    const auto first = line.find_first_not_of(" \t");
    const bool json = first != std::string::npos && line[first] == '{';
    const std::string needle = json ? "\"" + key + "\"" : key + "=";
    const size_t start = line.find(needle);
    if (start == std::string::npos) return "";
    size_t pos = line.find_first_not_of(" \t", start + needle.size());
    if (json) {
        if (pos == std::string::npos || line[pos] != ':') return "";
        pos = line.find_first_not_of(" \t", pos + 1);
    }
    if (pos == std::string::npos || line[pos] != '"') return "";
    ++pos;
    std::string raw;
    bool escaped = false;
    for (; pos < line.size(); ++pos) {
        const char ch = line[pos];
        if (escaped) {
            raw.push_back('\\');
            raw.push_back(ch);
            escaped = false;
            continue;
        }
        if (ch == '\\') {
            escaped = true;
            continue;
        }
        if (ch == '"') return json_unescape(raw);
        raw.push_back(ch);
    }
    throw std::runtime_error("unterminated quoted value for " + key);
}

bool valid_case_line(const std::string& line) {
    const auto first = line.find_first_not_of(" \t");
    return first != std::string::npos && line[first] != '#' &&
        line.find_first_of("\r\n") == std::string::npos &&
        std::count(line.begin(), line.end(), '|') == 4;
}

void add_case_if_present(
    const std::string& line,
    const std::string& key,
    std::set<std::string>& seen,
    std::vector<std::string>& out) {
    const std::string value = extract_quoted_value(line, key);
    if (value.empty()) return;
    if (!valid_case_line(value)) {
        throw std::runtime_error("extracted invalid case line from " + key + ": " + value);
    }
    if (seen.insert(value).second) out.push_back(value);
}

} // namespace

int main(int argc, char** argv) {
    try {
        if (has_arg(argc, argv, "--help")) {
            print_usage();
            return 0;
        }

        const std::string input_path = arg_value(argc, argv, "--input");
        const std::string out_path = arg_value(argc, argv, "--out");
        const std::string kind = arg_value(argc, argv, "--kind", "both");
        if (input_path.empty()) throw std::runtime_error("missing required --input path");
        if (out_path.empty()) throw std::runtime_error("missing required --out path");
        if (kind != "lower" && kind != "exact" && kind != "both") {
            throw std::runtime_error("--kind must be lower, exact, or both");
        }

        std::set<std::string> seen;
        std::vector<std::string> cases;
        std::ifstream input(input_path);
        if (!input) throw std::runtime_error("could not open input report: " + input_path);
        std::string line;
        while (std::getline(input, line)) {
            if (kind == "lower" || kind == "both") {
                add_case_if_present(line, "lower_bound_case", seen, cases);
            }
            if (kind == "exact" || kind == "both") {
                add_case_if_present(line, "exact_case", seen, cases);
            }
        }

        if (input.bad()) throw std::runtime_error("error reading report: " + input_path);
        if (cases.empty()) {
            std::cerr << "no matching cases, output unchanged\n";
            return 2;
        }

        const std::filesystem::path output(out_path);
        if (std::filesystem::exists(output) && std::filesystem::equivalent(input_path, output)) {
            throw std::runtime_error("input and output must differ");
        }
        if (output.has_parent_path()) {
            std::filesystem::create_directories(output.parent_path());
        }
        std::ofstream out(out_path, std::ios::binary);
        if (!out) throw std::runtime_error("could not write case file: " + out_path);
        out << "# name|max_depth|expect_depth|expect_no_solution_through|scramble\n";
        out << "# extracted_from=" << input_path << "\n";
        out << "# kind=" << kind << "\n";
        for (const std::string& c : cases) out << c << "\n";

        out.close();
        if (!out) throw std::runtime_error("incomplete case file: " + out_path);
        std::cout
            << "input=" << input_path << "\n"
            << "out=" << out_path << "\n"
            << "kind=" << kind << "\n"
            << "cases=" << cases.size() << "\n";
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << "\n";
        return 1;
    }
}
