// Подключаем Foundation для форматирования времени выполнения.
import Foundation
// Подключаем Metal для работы с графическим процессором (GPU).
import Metal

// Сохраняем результат одного запуска и два измерения времени в миллисекундах.
struct Sample {
    // Храним сумму Дирихле в 64-разрядном целом числе.
    let total: UInt64
    // Учитываем полное время от создания буфера команд до чтения ответа.
    let time: Double
    // Отдельно сохраняем время выполнения команд на GPU.
    let gpuTime: Double
}

// Вычисляем, сколько миллисекунд прошло с момента start.
func milliseconds(since start: DispatchTime) -> Double {
    // Находим разность двух показаний таймера в наносекундах и переводим её в миллисекунды.
    Double(DispatchTime.now().uptimeNanoseconds - start.uptimeNanoseconds) / 1_000_000
}

// Подготавливаем очередь команд и оба ядра один раз для всех запусков.
struct MetalDirichlet {
    let queue: MTLCommandQueue
    let calculate: MTLComputePipelineState
    let reduce: MTLComputePipelineState

    // Создаём объекты Metal. При ошибке подготовки ядра передаём её в main().
    init() throws {
        // Получаем GPU по умолчанию и создаём очередь для отправки ему команд.
        guard let device = MTLCreateSystemDefaultDevice(), let queue = device.makeCommandQueue() else {
            fatalError("Не удалось создать очередь команд Metal.")
        }
        // Загружаем библиотеку default.metallib, собранную из task-9.metal.
        let library = try device.makeDefaultLibrary(bundle: .main)
        // Ищем в библиотеке ядро dirichlet для вычисления частичных сумм.
        guard let first = library.makeFunction(name: "dirichlet"),
              // Ищем ядро reduceDirichlet для объединения этих сумм.
              let second = library.makeFunction(name: "reduceDirichlet") else {
            fatalError("В default.metallib не найдены ядра для суммы Дирихле.")
        }
        // Сохраняем очередь команд для повторных запусков.
        self.queue = queue
        // Подготавливаем ядро dirichlet к выполнению на выбранном GPU.
        calculate = try device.makeComputePipelineState(function: first)
        // Подготавливаем ядро reduceDirichlet для того же GPU.
        reduce = try device.makeComputePipelineState(function: second)
    }

    // Выполняем серию измерений для заданного числа групп и потоков в группе.
    func measure(n: UInt32, groups: Int, threads: Int) throws -> [Sample] {
        // Получаем устройство, для которого создали очередь команд.
        let device = queue.device
        // Копируем N в переменную, чтобы передать её адрес в setBytes().
        var limit = n
        // Вычисляем общее число потоков сетки. Каждый поток запишет одну частичную сумму.
        var count = UInt32(groups * threads)
        // Определяем размер буфера в байтах из расчёта на одно число UInt64 для каждого потока.
        let bytes = Int(count) * MemoryLayout<UInt64>.stride
        // Выделяем на GPU буфер partials. Оба ядра работают с ним без участия CPU.
        guard let partials = device.makeBuffer(length: bytes, options: .storageModePrivate),
              // Для ответа выделяем общий для CPU и GPU буфер на одно число UInt64.
              let output = device.makeBuffer(length: MemoryLayout<UInt64>.stride, options: .storageModeShared) else {
            fatalError("Не удалось выделить память для частичных сумм.")
        }

        // Запускаем оба ядра один раз и возвращаем результат измерения.
        func run() throws -> Sample {
            // Начинаем отсчёт полного времени после подготовки ядер и выделения памяти.
            let start = DispatchTime.now()
            // Создаём буфер команд и объект для записи в него вычислительных команд.
            guard let commands = queue.makeCommandBuffer(), let encoder = commands.makeComputeCommandEncoder() else {
                fatalError("Не удалось создать буфер команд Metal.")
            }
            // Выбираем ядро dirichlet для вычисления частичных сумм.
            encoder.setComputePipelineState(calculate)
            // Копируем значение N в аргумент [[buffer(0)]] первого ядра.
            encoder.setBytes(&limit, length: MemoryLayout<UInt32>.stride, index: 0)
            // Подключаем partials к аргументу [[buffer(1)]] без смещения от начала буфера.
            encoder.setBuffer(partials, offset: 0, index: 1)
            // Задаём число групп и число потоков в группе вдоль оси X. По осям Y и Z оставляем единицы.
            encoder.dispatchThreadgroups(MTLSize(width: groups, height: 1, depth: 1), threadsPerThreadgroup: MTLSize(width: threads, height: 1, depth: 1))

            // Второе ядро читает тот же буфер partials и возвращает одну сумму.
            encoder.setComputePipelineState(reduce)
            // Теперь через [[buffer(0)]] передаём число частичных сумм. Буфер [[buffer(1)]] остаётся подключённым.
            encoder.setBytes(&count, length: MemoryLayout<UInt32>.stride, index: 0)
            // Подключаем output к аргументу [[buffer(2)]] для записи итоговой суммы.
            encoder.setBuffer(output, offset: 0, index: 2)
            // Записываем команду запуска одной группы из 256 потоков.
            encoder.dispatchThreadgroups(MTLSize(width: 1, height: 1, depth: 1), threadsPerThreadgroup: MTLSize(width: 256, height: 1, depth: 1))
            // Заканчиваем запись вычислительных команд.
            encoder.endEncoding()
            // Отправляем записанные команды на GPU.
            commands.commit()
            // Ждём, пока GPU закончит работу, прежде чем читать результат.
            commands.waitUntilCompleted()
            // Если при выполнении команд возникла ошибка, передаём её из run().
            if let error = commands.error { throw error }
            // Читаем из общего буфера одно 64-разрядное целое число.
            let total = output.contents().load(as: UInt64.self)
            // Завершаем измерение полного времени после чтения результата.
            let elapsed = milliseconds(since: start)
            // По меткам начала и конца работы GPU находим время двух ядер и переводим секунды в миллисекунды.
            return Sample(total: total, time: elapsed, gpuTime: (commands.gpuEndTime - commands.gpuStartTime) * 1000)
        }

        // Запоминаем время начала прогрева для выбранной сетки.
        let start = DispatchTime.now()
        // Выполняем пробные запуски не менее 50 мс. Их результаты в серию не включаем.
        repeat {
            _ = try run()
        } while milliseconds(since: start) < 50
        // После прогрева выполняем пять запусков и возвращаем все пять измерений.
        return try (0..<5).map { _ in try run() }
    }
}

// Указываем Swift, что запуск программы начинается с метода Task9.main().
@main
struct Task9 {
    // Объявляем метод main(), который может завершиться с ошибкой.
    static func main() throws {
        // Пропускаем имя программы и оставляем только аргументы командной строки.
        var args = Array(CommandLine.arguments.dropFirst())
        // Проверяем, запросил ли скрипт benchmark.py вывод отдельных измерений в формате CSV.
        let csv = args.first == "--csv"
        // Убираем флаг --csv перед чтением числовых параметров.
        if csv { args.removeFirst() }
        // Если N не указано, берём один миллиард слагаемых.
        if args.isEmpty { args = ["1000000000"] }
        // Если указано только N, запускаем 512 групп по 512 потоков.
        if args.count == 1 { args += ["512", "512"] }
        // Проверяем диапазон N и наличие пары значений для каждой указанной сетки.
        guard args.count % 2 == 1, let n = UInt32(args[0]), (1...UInt32(Int32.max)).contains(n) else {
            print("Запуск: task-9-metal [--csv] N [группы потоки ...]")
            exit(2)
        }

        // Подготавливаем очередь команд и оба вычислительных ядра.
        let metal = try MetalDirichlet()
        // Узнаём, сколько потоков в группе допускает первое ядро на выбранном GPU.
        let limit = metal.calculate.maxTotalThreadsPerThreadgroup
        if csv {
            // Выводим названия столбцов CSV в том же порядке, что и результаты измерений.
            print("n,groups,threads,total,time_ms,gpu_ms")
        } else {
            // Выводим название GPU и число потоков в одной SIMD-группе.
            print("GPU: \(metal.queue.device.name), ширина SIMD-группы: \(metal.calculate.threadExecutionWidth)")
        }
        // Для каждой сетки читаем сначала число групп, затем число потоков в группе.
        for i in stride(from: 1, to: args.count, by: 2) {
            // Проверяем размер группы. Ограничиваем шаг цикла, чтобы при сложении i + stride не переполнить uint.
            guard let groups = Int(args[i]), let threads = Int(args[i + 1]),
                  (1...limit).contains(threads), (1...Int(Int32.max) / threads).contains(groups) else {
                print("Укажите положительное число групп и от 1 до \(limit) потоков в группе.")
                exit(2)
            }
            // Выполняем прогрев и пять измерений для очередной сетки.
            let samples = try metal.measure(n: n, groups: groups, threads: threads)
            if csv {
                // Записываем каждое измерение отдельной строкой CSV.
                for sample in samples {
                    print("\(n),\(groups),\(threads),\(sample.total),\(sample.time),\(sample.gpuTime)")
                }
            } else {
                // При обычном запуске выводим параметры сетки и сумму Дирихле.
                print("Групп: \(groups), потоков в группе: \(threads), медиана пяти запусков")
                print("D(\(n)) = \(samples[0].total)")
                // Находим медиану полного времени. Это третье из пяти значений после сортировки.
                print(String(format: "Time = %.6f ms", samples.map(\.time).sorted()[2]))
                // Отдельно находим медиану времени выполнения команд на GPU.
                print(String(format: "GPU = %.6f ms", samples.map(\.gpuTime).sorted()[2]))
            }
        }
    }
}
