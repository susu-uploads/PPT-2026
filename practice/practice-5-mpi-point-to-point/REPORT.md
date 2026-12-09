# Практическая работа №5

Бабушкин Михаил Вадимович. Технологии параллельного программирования.

## Реализация

Программы реализуют схемы «эстафетная палочка», «мастер-рабочие», «сдвиг по кольцу» и «каждый каждому». main инициализирует MPI, получает ранг и размер группы, вызывает run и завершает MPI. Учебные обмены сообщениями находятся внутри run. Случай одного процесса сохраняет корректное поведение без блокирующей отправки самому себе.

У task-13–task-16 нет пользовательских параметров; число процессов задаёт mpirun.

Исходники находятся непосредственно в каталоге практики. Каждый независимый `.cpp` имеет собственную точку входа; вся практика собирается одной командой CMake.

## ИСХОДНЫЙ КОД

### task-13.cpp

```cpp
#include <cstdio>
#include <mpi.h>

int run(int rank, int size) {

    int value = 0;
    // Отдельный случай исключает блокирующую отправку самому себе.
    if (size == 1) {
        std::printf("[0]: receive message '0'\n");
    // Процесс 0 первым отправляет 0, затем ждёт возврата эстафеты от последнего процесса.
    } else if (rank == 0) {
        MPI_Send(&value, 1, MPI_INT, 1, 0, MPI_COMM_WORLD);
        MPI_Recv(&value, 1, MPI_INT, size - 1, 0, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
        std::printf("[0]: receive message '%d'\n", value);
    } else {
        // Рабочий процесс сначала получает значение от предыдущего соседа.
        MPI_Recv(&value, 1, MPI_INT, rank - 1, 0, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
        std::printf("[%d]: receive message '%d'\n", rank, value);
        // Перед пересылкой полученное значение увеличивается на единицу.
        ++value;
        MPI_Send(&value, 1, MPI_INT, (rank + 1) % size, 0, MPI_COMM_WORLD);
    }
    return 0;
}

int main(int argc, char **argv) {
    // Инициализация выполняется один раз в каждом уже запущенном MPI-процессе.
    MPI_Init(&argc, &argv);
    int rank, size;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);
    const int result = run(rank, size);
    // Все обмены завершены; процесс освобождает ресурсы MPI перед выходом.
    MPI_Finalize();
    return result;
}
```

### task-14.cpp

```cpp
#include <cstdio>
#include <mpi.h>

int run(int rank, int size) {

    // Мастер принимает отдельное сообщение от каждого рабочего без фиксированного порядка.
    if (rank == 0) {
        for (int i = 1; i < size; ++i) {
            int value;
            MPI_Status status;
            MPI_Recv(&value, 1, MPI_INT, MPI_ANY_SOURCE, 0, MPI_COMM_WORLD, &status);
            std::printf("receive message '%d' from %d\n", value, status.MPI_SOURCE);
        }
    } else
        // Каждый рабочий отправляет мастеру собственный номер.
        MPI_Send(&rank, 1, MPI_INT, 0, 0, MPI_COMM_WORLD);
    return 0;
}

int main(int argc, char **argv) {
    // Инициализация выполняется один раз в каждом уже запущенном MPI-процессе.
    MPI_Init(&argc, &argv);
    int rank, size;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);
    const int result = run(rank, size);
    // Все обмены завершены; процесс освобождает ресурсы MPI перед выходом.
    MPI_Finalize();
    return result;
}
```

### task-15.cpp

```cpp
#include <cstdio>
#include <mpi.h>

int run(int rank, int size) {

    int value = -1;
    // Операция по модулю замыкает последний и первый процессы в кольцо.
    const int next = (rank + 1) % size, previous = (rank - 1 + size) % size;
    // Отправка и приём запускаются до ожидания завершения, чтобы избежать взаимной блокировки.
    MPI_Request requests[2];
    MPI_Isend(&rank, 1, MPI_INT, next, 0, MPI_COMM_WORLD, &requests[0]);
    MPI_Irecv(&value, 1, MPI_INT, previous, 0, MPI_COMM_WORLD, &requests[1]);
    MPI_Waitall(2, requests, MPI_STATUSES_IGNORE);
    std::printf("[%d]: receive message '%d'\n", rank, value);
    return 0;
}

int main(int argc, char **argv) {
    // Инициализация выполняется один раз в каждом уже запущенном MPI-процессе.
    MPI_Init(&argc, &argv);
    int rank, size;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);
    const int result = run(rank, size);
    // Все обмены завершены; процесс освобождает ресурсы MPI перед выходом.
    MPI_Finalize();
    return result;
}
```

### task-16.cpp

```cpp
#include <cstdio>
#include <mpi.h>
#include <vector>

int run(int rank, int size) {

    // Для каждого отправителя выделен отдельный буфер приёма.
    std::vector<int> values(size);
    std::vector<MPI_Request> requests(2 * (size - 1));
    int count = 0;
    // Каждый процесс отправляет свой номер всем остальным.
    for (int destination = 0; destination < size; ++destination) {
        if (destination != rank)
            MPI_Isend(&rank, 1, MPI_INT, destination, 0, MPI_COMM_WORLD, &requests[count++]);
    }
    // Все приёмы размещаются до ожидания отправок, чтобы исключить зависимость от буферизации MPI.
    for (int source = 0; source < size; ++source) {
        if (source != rank)
            MPI_Irecv(&values[source], 1, MPI_INT, source, 0, MPI_COMM_WORLD, &requests[count++]);
    }
    MPI_Waitall(count, requests.data(), MPI_STATUSES_IGNORE);
    // Вывод выполняется после завершения всех приёмов.
    for (int source = 0; source < size; ++source) {
        if (source != rank)
            std::printf("[%d]: receive message '%d' from %d\n", rank, values[source], source);
    }
    return 0;
}

int main(int argc, char **argv) {
    // Инициализация выполняется один раз в каждом уже запущенном MPI-процессе.
    MPI_Init(&argc, &argv);
    int rank, size;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);
    const int result = run(rank, size);
    // Все обмены завершены; процесс освобождает ресурсы MPI перед выходом.
    MPI_Finalize();
    return result;
}
```

## Среда и сборка

Apple M4 Max; 14 физических и логических CPU-ядер, 36 GiB RAM; macOS 15.8, ARM64.

```text
cmake 4.4.4
libomp 23.1.3
llvm 23.1.3_1
open-mpi 5.0.11
```

Команды выполняются из каталога этой практики. Первоначальная установка зависимостей:

```bash
brew install llvm libomp open-mpi cmake
```

```bash
cmake -S . -B .cache/build -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_CXX_COMPILER="$(brew --prefix llvm)/bin/clang++"
cmake --build .cache/build -j 4
```

Число потоков для программ без собственного параметра задаёт `OMP_NUM_THREADS`; динамическое изменение размера команды отключено. MPI-программы запускаются через `mpirun --bind-to none -np P`. Порядок строк от разных исполнителей не фиксируется.

## Проверка

Практика проверяется компиляцией и прямыми запусками бинарей без тестовых файлов и фреймворка. Входные данные отсутствуют. Проверяются формат вывода, отправители, получатели, значения и количество сообщений; порядок строк от разных процессов и порядок приёма мастером не фиксируются. MPI-программы запускаются с 1, 2, 3 и 4 процессами, включая случай одного процесса. Примеры методички проверяются с четырьмя процессами для заданий 13–15 и с тремя для задания 16.

## Эксперименты


```bash
mpirun --bind-to none -np 4 .cache/build/task-13
```

```text
[1]: receive message '0'
[2]: receive message '1'
[3]: receive message '2'
[0]: receive message '3'
```

```bash
mpirun --bind-to none -np 4 .cache/build/task-14
```

```text
receive message '3' from 3
receive message '1' from 1
receive message '2' from 2
```

```bash
mpirun --bind-to none -np 4 .cache/build/task-15
```

```text
[2]: receive message '1'
[0]: receive message '3'
[1]: receive message '0'
[3]: receive message '2'
```

```bash
mpirun --bind-to none -np 3 .cache/build/task-16
```

```text
[2]: receive message '0' from 0
[2]: receive message '1' from 1
[0]: receive message '1' from 1
[0]: receive message '2' from 2
[1]: receive message '0' from 0
[1]: receive message '2' from 2
```

## Контрольные вопросы

### 1. Рассказать общую схему межпроцессного обмена (перечислить участников, указать порядок действий).

Эстафета: процесс 0 отправляет 0 процессу 1 и принимает результат от последнего; остальные принимают, увеличивают и пересылают значение. Мастер–рабочие: рабочие отправляют ранги мастеру 0, который принимает сообщения от любого отправителя. Кольцо: каждый инициирует отправку следующему и приём от предыдущего, затем ожидает завершения обеих операций. Каждый каждому: процесс инициирует отправки всем остальным и приёмы от всех остальных, затем ожидает завершения всех операций и выводит полученные сообщения.

### 2. Данные какого типа передают все функции MPI? Привести общий формат функции передачи сообщений. Какие объекты идентифицируются этими параметрами?

MPI передаёт элементы буфера по описанию MPI_Datatype, например MPI_INT или MPI_DOUBLE. Общие параметры посылки: адрес buf, count, datatype, dest, tag, comm; приём дополнительно возвращает status. dest/source обозначают ранг, tag — тип сообщения в контексте приложения, comm — контекст обмена. Произвольный C++-объект с указателями нельзя передавать как готовую структуру памяти без сериализации или подходящего типа.

### 3. Рассказать про реализованные в MPI классификации механизмов передачи сообщений.

Различают точечные и коллективные коммуникации, блокирующие и неблокирующие операции. Отдельно определены стандартный, синхронный, буферизованный и готовый режимы посылки. Блокирующая стандартная посылка не обязательно ждёт входа получателя: это зависит от буферизации, поэтому на неё нельзя опираться для предотвращения тупика.

### 4. Для каждой задачи пояснить, почему для этого использован именно этот вид функций, получен ли прирост эффективности за счет их использования?

В эстафете порядок MPI_Send/MPI_Recv передаёт зависимость между соседями. В схеме мастер–рабочие MPI_ANY_SOURCE позволяет мастеру принимать сообщение без ожидания конкретного рабочего. В кольце и полном обмене MPI_Isend и MPI_Irecv инициируют операции без ожидания их завершения; MPI_Waitall вызывается после размещения всех отправок и приёмов. До завершения запросов буферы отправки не изменяются, а результаты приёма не читаются. Это исключает взаимную блокировку из-за ожидания отправок до начала приёмов. Эти упражнения проверяют схемы сообщений; измеренного превосходства по времени над другой реализацией здесь не заявляется.

### 5. Как избежать синхронизации в порядке приема сообщений без смены функции? Как в этом случае определить отправителя сообщения?

Для приёма очередного доступного сообщения MPI_Recv использует MPI_ANY_SOURCE. После приёма фактический отправитель определяется по status.MPI_SOURCE. Это устраняет обязательное ожидание конкретного ранга, сохраняя блокирующий приём. Такой приём реализован в задании 14.

## Вывод

Все четыре схемы дают ожидаемые значения при P=1,2,3,4 и завершаются за установленное время. В заданиях 15–16 неблокирующие отправки и приёмы завершаются через MPI_Waitall без зависимости от внутренних MPI-буферов. Формат соответствует разделам «Выходные данные», а состав сообщений — примерам методички; глобальный порядок строк не является частью результата.

## Источники

- [Лабораторная работа №5.pdf](<Лабораторная работа №5.pdf>).
- [Типовые контрольные вопросы №5.docx](<Типовые контрольные вопросы №5.docx>): исходные контрольные вопросы.
- [Спецификации OpenMP](https://www.openmp.org/specifications/) и [документация Open MPI](https://docs.open-mpi.org/en/v5.0.x/). Ответы учитывают используемую среду macOS.
