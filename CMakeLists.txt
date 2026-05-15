cmake_minimum_required(VERSION 3.24)

project(fto_gods_number LANGUAGES CXX CUDA)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CUDA_STANDARD 17)
set(CMAKE_CUDA_STANDARD_REQUIRED ON)

add_library(fto_core
    src/alg.cpp
    src/candidate_score_cuda.cu
    src/center_bridge.cpp
    src/center_bridge_cuda.cu
    src/ida.cpp
    src/move.cpp
    src/pdb.cpp
    src/pdb_cuda.cu
    src/rank.cpp
)

target_include_directories(fto_core PUBLIC include)
set_target_properties(fto_core PROPERTIES CUDA_ARCHITECTURES 86)

if (MSVC)
    target_compile_options(fto_core PRIVATE $<$<COMPILE_LANGUAGE:CXX>:/W4 /permissive->)
else()
    target_compile_options(fto_core PRIVATE $<$<COMPILE_LANGUAGE:CXX>:-Wall -Wextra -Wpedantic>)
endif()

add_executable(fto_tool tools/fto_tool.cpp)
target_link_libraries(fto_tool PRIVATE fto_core)
set_target_properties(fto_tool PROPERTIES CUDA_ARCHITECTURES 86)

add_executable(fto_verify_cases tools/fto_verify_cases.cpp)
target_link_libraries(fto_verify_cases PRIVATE fto_core)
set_target_properties(fto_verify_cases PROPERTIES CUDA_ARCHITECTURES 86)

add_executable(fto_find_candidates tools/fto_find_candidates.cpp)
target_link_libraries(fto_find_candidates PRIVATE fto_core)
set_target_properties(fto_find_candidates PROPERTIES CUDA_ARCHITECTURES 86)

add_executable(fto_benchmark_candidates tools/fto_benchmark_candidates.cpp)
target_link_libraries(fto_benchmark_candidates PRIVATE fto_core)
set_target_properties(fto_benchmark_candidates PROPERTIES CUDA_ARCHITECTURES 86)

add_executable(fto_center_bridge_pdb tools/fto_center_bridge_pdb.cpp)
target_link_libraries(fto_center_bridge_pdb PRIVATE fto_core)
set_target_properties(fto_center_bridge_pdb PROPERTIES CUDA_ARCHITECTURES 86)

add_executable(fto_handoff_manifest tools/fto_handoff_manifest.cpp)
target_link_libraries(fto_handoff_manifest PRIVATE fto_core)
set_target_properties(fto_handoff_manifest PROPERTIES CUDA_ARCHITECTURES 86)

add_executable(fto_mine_stabilizers tools/fto_mine_stabilizers.cpp)
target_link_libraries(fto_mine_stabilizers PRIVATE fto_core)
set_target_properties(fto_mine_stabilizers PROPERTIES CUDA_ARCHITECTURES 86)

add_executable(fto_extract_cases tools/fto_extract_cases.cpp)
set_target_properties(fto_extract_cases PROPERTIES CUDA_ARCHITECTURES 86)

add_executable(fto_tests tests/fto_tests.cpp)
target_link_libraries(fto_tests PRIVATE fto_core)
set_target_properties(fto_tests PROPERTIES CUDA_ARCHITECTURES 86)

enable_testing()
add_test(NAME fto_tests COMMAND fto_tests)
add_test(
    NAME fto_verify_cases
    COMMAND fto_verify_cases --cases "${CMAKE_CURRENT_SOURCE_DIR}/tests/cases/shallow_cases.txt")
add_test(
    NAME fto_find_candidates
    COMMAND fto_find_candidates --samples 16 --scramble-length 6 --keep 3 --seed 123 --prove-max-depth 1)
add_test(
    NAME fto_find_candidates_hill_climb
    COMMAND fto_find_candidates --mode hill-climb --samples 8 --restarts 2 --steps 4 --scramble-length 8 --keep 3 --seed 456)
add_test(
    NAME fto_handoff_manifest
    COMMAND fto_handoff_manifest --root "${CMAKE_CURRENT_SOURCE_DIR}" --verify)
add_test(
    NAME fto_mine_stabilizers
    COMMAND fto_mine_stabilizers --max-depth 2 --keep 3 --jsonl)
add_test(
    NAME fto_extract_cases
    COMMAND fto_extract_cases
        --input "${CMAKE_CURRENT_SOURCE_DIR}/tests/fixtures/candidate_report_smoke.jsonl"
        --out "${CMAKE_CURRENT_BINARY_DIR}/extracted_cases_smoke.txt"
        --kind both)
