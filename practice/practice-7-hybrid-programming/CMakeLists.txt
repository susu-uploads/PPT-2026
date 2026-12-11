cmake_minimum_required(VERSION 3.20)
project(PPTPractice7 LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

find_package(OpenMP REQUIRED COMPONENTS CXX)

find_package(MPI REQUIRED COMPONENTS CXX)

add_executable(task-30 "task-30.cpp")
target_compile_options(task-30 PRIVATE -Wall -Wextra -Wpedantic)
target_link_libraries(task-30 PRIVATE OpenMP::OpenMP_CXX MPI::MPI_CXX)

add_executable(task-31 "task-31.cpp")
target_compile_options(task-31 PRIVATE -Wall -Wextra -Wpedantic)
target_link_libraries(task-31 PRIVATE OpenMP::OpenMP_CXX MPI::MPI_CXX)

add_executable(task-32 "task-32.cpp")
target_compile_options(task-32 PRIVATE -Wall -Wextra -Wpedantic)
target_link_libraries(task-32 PRIVATE OpenMP::OpenMP_CXX MPI::MPI_CXX)

add_executable(question-8-1 "question-8-1.cpp")
target_compile_options(question-8-1 PRIVATE -Wall -Wextra -Wpedantic)

add_executable(question-8-2 "question-8-2.cpp")
target_compile_options(question-8-2 PRIVATE -Wall -Wextra -Wpedantic)
target_link_libraries(question-8-2 PRIVATE OpenMP::OpenMP_CXX)

add_executable(question-8-3 "question-8-3.cpp")
target_compile_options(question-8-3 PRIVATE -Wall -Wextra -Wpedantic)
target_link_libraries(question-8-3 PRIVATE MPI::MPI_CXX)

add_executable(question-8-4 "question-8-4.cpp")
target_compile_options(question-8-4 PRIVATE -Wall -Wextra -Wpedantic)
target_link_libraries(question-8-4 PRIVATE OpenMP::OpenMP_CXX MPI::MPI_CXX)
