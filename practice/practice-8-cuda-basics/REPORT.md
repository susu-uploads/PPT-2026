# Практическое задание № 8. Запуск вычислительного ядра на GPU

Бабушкин Михаил Вадимович, ЕТ-228. Технологии параллельного программирования.

## Задание 8

[Задание](TASK.md) рассчитано на CUDA. Мой Mac с чипом Apple M4 Max её не поддерживает, поэтому я использовал аналог CUDA в macOS — Metal.

Программа состоит из двух частей. Функция `main()` из файла [`task-8.swift`](task-8.swift) написана на Swift и выполняется на центральном процессоре (CPU). Она выделяет память для результата и запускает на графическом процессоре (GPU) ядро `HelloKernel` из файла [`task-8.metal`](task-8.metal).

В Metal спецификатор [`kernel`](https://developer.apple.com/documentation/metal/performing-calculations-on-a-gpu) объявляет функцию `HelloKernel` ядром (рисунок 1). Тип `void` означает, что функция не возвращает значение. Ядро записывает результат в [общий буфер](https://developer.apple.com/documentation/metal/mtlstoragemode/shared) `output`, доступный CPU и GPU (рисунок 2). В CUDA аналогом `kernel` служит спецификатор [`__global__`](https://docs.nvidia.com/cuda/archive/12.0.1/cuda-c-programming-guide/index.html#global).

Метод [`dispatchThreadgroups`](https://developer.apple.com/documentation/metal/mtlcomputecommandencoder/dispatchthreadgroups%28_%3Athreadsperthreadgroup%3A%29) записывает команду запуска ядра. Первый аргумент задаёт число групп в сетке, второй — число потоков в группе. Их произведение определяет общее число потоков. В CUDA для этого служит конструкция [`<<<gridDim, blockDim>>>`](https://docs.nvidia.com/cuda/archive/12.0.1/cuda-c-programming-guide/index.html#execution-configuration), например `HelloKernel<<<1, 1>>>()` для одного блока с одним потоком.

Внутри каждой группы Metal распределяет потоки по [SIMD-группам](https://developer.apple.com/documentation/metal/creating-threads-and-threadgroups) (Single Instruction, Multiple Data). SIMD-группа — это потоки, которые одновременно выполняют одну инструкцию над разными данными. Для ядра `HelloKernel` на Apple M4 Max свойство [`threadExecutionWidth`](https://developer.apple.com/documentation/metal/mtlcomputepipelinestate/threadexecutionwidth) равно 32. При запуске одного потока активна только одна из 32 позиций SIMD-группы.

Вызов `dispatchThreadgroups(one, threadsPerThreadgroup: one)` задаёт одну группу с одним потоком, поскольку оба размера равны `1 × 1 × 1` (рисунок 3). Метод [`commit()`](https://developer.apple.com/documentation/metal/mtlcommandbuffer/commit%28%29) отправляет команды на GPU асинхронно. Поток GPU записывает в буфер `output` 12 символов строки и завершающий нулевой байт. Вызов [`waitUntilCompleted()`](https://developer.apple.com/documentation/metal/mtlcommandbuffer/waituntilcompleted%28%29) позволяет CPU дождаться окончания записи. Затем программа прочитала из буфера строку «Hello world!», вывела её в консоль (рисунок 4) и завершилась с кодом 0.

## Рисунки

- [Рисунок 1 – Ядро HelloKernel в файле task-8.metal](БабушкинМВ-ЕТ228.pdf#page=3) (стр. 3)
- [Рисунок 2 – Функция main() в файле task-8.swift (начало)](БабушкинМВ-ЕТ228.pdf#page=3) (стр. 3)
- [Рисунок 3 – Функция main() в файле task-8.swift (окончание)](БабушкинМВ-ЕТ228.pdf#page=4) (стр. 4)
- [Рисунок 4 – Результат выполнения программы в Xcode](БабушкинМВ-ЕТ228.pdf#page=4) (стр. 4)

[Отчёт в Word](БабушкинМВ-ЕТ228.docx) · [Отчёт в PDF](БабушкинМВ-ЕТ228.pdf)
