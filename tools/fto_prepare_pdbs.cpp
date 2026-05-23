#include "runner_common.h"

int main(int argc, char** argv) {
    try {
        const fto_runner::Args args(argc, argv);
        const auto root = fto_runner::repo_root_from_cwd();
        const auto build = root / args.str("build-dir", "build");
        const auto fto_tool = fto_runner::exe_name(build, "fto_tool");
        const auto bridge_tool = fto_runner::exe_name(build, "fto_center_bridge_pdb");
        const auto manifest = fto_runner::exe_name(build, "fto_handoff_manifest");
        fto_runner::ensure_exists(fto_tool, "executable");
        fto_runner::ensure_exists(bridge_tool, "executable");
        fto_runner::ensure_exists(manifest, "executable");

        const bool gpu = args.boolean("gpu", true);
        const bool validate = args.boolean("validate", true);
        const bool force = args.boolean("force");
        const int edge_max_depth = args.integer("edge-max-depth", -1);
        const int bridge_max_depth = args.integer("bridge-max-depth", -1);
        const std::string edge_out = args.str("edge-pdb", "data/edge_full_3050.pdb");
        const auto log = root / args.str("log", "data/logs/prepare_pdbs.log");

        std::filesystem::create_directories(root / "data");
        std::filesystem::create_directories(root / "data/bridges");
        std::filesystem::create_directories(root / "data/logs");

        fto_runner::log_line(log, "prepare_pdbs started=" + fto_runner::now_iso());
        if (force || !std::filesystem::exists(root / edge_out)) {
            std::vector<std::string> edge_args = {
                "edge-pdb",
                "--out", edge_out,
                "--byte",
                "--progress",
                "--progress-log", "data/logs/edge_full_prepare.log"
            };
            if (edge_max_depth >= 0) {
                edge_args.push_back("--max-depth");
                edge_args.push_back(std::to_string(edge_max_depth));
            } else {
                edge_args.push_back("--until-complete");
            }
            if (gpu) edge_args.push_back("--gpu");
            if (validate) edge_args.push_back("--validate");
            fto_runner::run_or_throw(fto_runner::make_command(fto_tool, edge_args), log);
        } else {
            fto_runner::log_line(log, "prepare_pdbs edge_exists path=" + edge_out);
        }

        for (int full_orbit = 0; full_orbit <= 1; ++full_orbit) {
            const int mask_orbit = 1 - full_orbit;
            for (int mask_color = 0; mask_color < 4; ++mask_color) {
                const std::string base = "center_bridge_o" + std::to_string(full_orbit) +
                    "_m" + std::to_string(mask_orbit) + "_c" + std::to_string(mask_color);
                const std::string out = "data/bridges/" + base + ".pdb";
                if (!force && std::filesystem::exists(root / out)) {
                    fto_runner::log_line(log, "prepare_pdbs bridge_exists path=" + out);
                    continue;
                }
                std::vector<std::string> bridge_args = {
                    "--full-orbit", std::to_string(full_orbit),
                    "--mask-orbit", std::to_string(mask_orbit),
                    "--mask-color", std::to_string(mask_color),
                    "--out", out,
                    "--progress",
                    "--progress-log", "data/logs/" + base + "_prepare.log"
                };
                if (bridge_max_depth >= 0) {
                    bridge_args.push_back("--max-depth");
                    bridge_args.push_back(std::to_string(bridge_max_depth));
                }
                if (gpu) bridge_args.push_back("--gpu");
                if (validate) bridge_args.push_back("--validate");
                fto_runner::run_or_throw(fto_runner::make_command(bridge_tool, bridge_args), log);
            }
        }

        fto_runner::run_or_throw(fto_runner::make_command(manifest,
            {"--root", ".", "--verify", "--out", "data/handoff_manifest.txt"}), log);
        fto_runner::log_line(log, "prepare_pdbs finished=" + fto_runner::now_iso());
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << "\n";
        return 1;
    }
}
