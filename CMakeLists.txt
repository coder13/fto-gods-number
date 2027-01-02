cmake_minimum_required(VERSION 3.24)

option(FTO_ENABLE_CUDA "Build CUDA-accelerated tools" ON)

if (FTO_ENABLE_CUDA)
    project(fto_gods_number LANGUAGES CXX CUDA)
else()
    project(fto_gods_number LANGUAGES CXX)
endif()

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if (FTO_ENABLE_CUDA)
    set(CMAKE_CUDA_STANDARD 17)
    set(CMAKE_CUDA_STANDARD_REQUIRED ON)
endif()

set(FTO_CUDA_ARCHITECTURES "native" CACHE STRING
    "CUDA architectures to build for. Use native on the VM, 86 for RTX 3050, 89 for Ada/L4/L40S/4090, or 90 for H100/H200.")

function(fto_set_cuda_architectures target_name)
    if (FTO_ENABLE_CUDA)
        set_target_properties(${target_name} PROPERTIES
            CUDA_ARCHITECTURES "${FTO_CUDA_ARCHITECTURES}")
    endif()
endfunction()

set(FTO_CORE_SOURCES
    native/src/alg.cpp
    native/src/center_bridge.cpp
    native/src/ida.cpp
    native/src/move.cpp
    native/src/pdb.cpp
    native/src/rank.cpp
)
if (FTO_ENABLE_CUDA)
    list(APPEND FTO_CORE_SOURCES
        native/src/candidate_score_cuda.cu
        native/src/center_bridge_cuda.cu
        native/src/pdb_cuda.cu)
else()
    list(APPEND FTO_CORE_SOURCES native/src/cuda_stubs.cpp)
endif()

add_library(fto_core ${FTO_CORE_SOURCES})

target_include_directories(fto_core PUBLIC native/include)
fto_set_cuda_architectures(fto_core)
add_compile_definitions(NOMINMAX)

if (MSVC)
    target_compile_options(fto_core PRIVATE $<$<COMPILE_LANGUAGE:CXX>:/W4 /permissive->)
else()
    target_compile_options(fto_core PRIVATE $<$<COMPILE_LANGUAGE:CXX>:-Wall -Wextra -Wpedantic>)
endif()

add_executable(fto_tool native/tools/fto_tool.cpp)
target_link_libraries(fto_tool PRIVATE fto_core)
fto_set_cuda_architectures(fto_tool)

add_executable(fto_verify_cases lower/fto_verify_cases.cpp)
target_link_libraries(fto_verify_cases PRIVATE fto_core)
fto_set_cuda_architectures(fto_verify_cases)

add_executable(fto_find_candidates lower/fto_find_candidates.cpp)
target_link_libraries(fto_find_candidates PRIVATE fto_core)
fto_set_cuda_architectures(fto_find_candidates)

add_executable(fto_benchmark_candidates lower/fto_benchmark_candidates.cpp)
target_link_libraries(fto_benchmark_candidates PRIVATE fto_core)
fto_set_cuda_architectures(fto_benchmark_candidates)

add_executable(fto_center_bridge_pdb native/tools/fto_center_bridge_pdb.cpp)
target_link_libraries(fto_center_bridge_pdb PRIVATE fto_core)
fto_set_cuda_architectures(fto_center_bridge_pdb)

add_executable(fto_handoff_manifest native/tools/fto_handoff_manifest.cpp)
target_link_libraries(fto_handoff_manifest PRIVATE fto_core)
fto_set_cuda_architectures(fto_handoff_manifest)

add_executable(fto_mine_stabilizers lower/fto_mine_stabilizers.cpp)
target_link_libraries(fto_mine_stabilizers PRIVATE fto_core)
fto_set_cuda_architectures(fto_mine_stabilizers)

add_executable(fto_extract_cases lower/fto_extract_cases.cpp)
fto_set_cuda_architectures(fto_extract_cases)

add_executable(fto_prepare_pdbs native/tools/fto_prepare_pdbs.cpp)

add_executable(fto_facilitator_worker native/tools/fto_facilitator_worker.cpp)

add_executable(fto_client_app native/tools/fto_client_app.cpp)

if (WIN32)
    target_link_libraries(fto_facilitator_worker PRIVATE ws2_32)
    target_link_libraries(fto_client_app PRIVATE ws2_32)
endif()

add_executable(fto_tests tests/fto_tests.cpp)
target_link_libraries(fto_tests PRIVATE fto_core)
fto_set_cuda_architectures(fto_tests)

install(TARGETS
    fto_tool
    fto_verify_cases
    fto_center_bridge_pdb
    fto_handoff_manifest
    fto_prepare_pdbs
    fto_facilitator_worker
    fto_client_app
    RUNTIME DESTINATION .)
install(DIRECTORY tests/cases DESTINATION tests)

set(CPACK_PACKAGE_NAME "fto-worker")
set(CPACK_PACKAGE_VENDOR "FTO God's Number Workbench")
set(FTO_RELEASE_VERSION "0.1.0" CACHE STRING "Release/package version")
set(CPACK_PACKAGE_VERSION "${FTO_RELEASE_VERSION}")
set(CPACK_PACKAGE_FILE_NAME
    "${CPACK_PACKAGE_NAME}-${CPACK_PACKAGE_VERSION}-${CMAKE_SYSTEM_NAME}-${CMAKE_SYSTEM_PROCESSOR}")
set(CPACK_GENERATOR "ZIP")
include(CPack)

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
