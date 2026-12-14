// Подключаем Metal для работы с графическим процессором (GPU).
import Metal

// Указываем Swift, что запуск программы начинается с метода Task8.main().
@main
// Объявляем структуру Task8, в которой находится метод main().
struct Task8 {
    // Объявляем метод main(), который может завершиться с ошибкой.
    static func main() throws {
        // Получаем GPU по умолчанию. Если он недоступен, выполняем блок else.
        guard let gpu = MTLCreateSystemDefaultDevice() else {
            // Сообщаем, что Metal не нашёл доступный GPU.
            print("Нет доступного устройства Metal.")
            // Завершаем программу с кодом ошибки 1.
            exit(1)
        }

        // Загружаем библиотеку default.metallib, собранную из task-8.metal.
        let library = try gpu.makeDefaultLibrary(bundle: .main)
        // Ищем в библиотеке ядро по имени HelloKernel.
        guard let kernel = library.makeFunction(name: "HelloKernel") else {
            // Сообщаем, что в библиотеке нет функции с таким именем.
            print("В default.metallib не найдено ядро HelloKernel.")
            // Завершаем программу с кодом ошибки 1.
            exit(1)
        }

        // Выделяем общий для CPU и GPU буфер на 12 символов и завершающий нулевой байт.
        guard let output = gpu.makeBuffer(length: 13, options: .storageModeShared),
            // Создаём очередь для отправки команд на GPU.
            let queue = gpu.makeCommandQueue(),
            // Создаём буфер команд для одного запуска ядра.
            let commands = queue.makeCommandBuffer(),
            // Создаём объект для записи вычислительных команд в этот буфер.
            let encoder = commands.makeComputeCommandEncoder() else {
            // Сообщаем, что один из объектов для запуска создать не удалось.
            print("Не удалось подготовить запуск HelloKernel.")
            // Завершаем программу с кодом ошибки 1.
            exit(1)
        }

        // Подготавливаем ядро HelloKernel к выполнению на выбранном GPU.
        let pipeline = try gpu.makeComputePipelineState(function: kernel)
        // Задаём размер 1 × 1 × 1 по осям X, Y и Z.
        let one = MTLSize(width: 1, height: 1, depth: 1)

        // Выбираем подготовленное ядро для следующего запуска.
        encoder.setComputePipelineState(pipeline)
        // Подключаем output к аргументу [[buffer(0)]] без смещения от начала буфера.
        encoder.setBuffer(output, offset: 0, index: 0)
        // Записываем команду запуска одной группы с одним потоком.
        encoder.dispatchThreadgroups(one, threadsPerThreadgroup: one)
        // Заканчиваем запись вычислительных команд.
        encoder.endEncoding()
        // Отправляем записанные команды на GPU.
        commands.commit()
        // Ждём, пока GPU закончит работу, прежде чем читать результат.
        commands.waitUntilCompleted()
        // Если при выполнении команд возникла ошибка, передаём её из main().
        if let error = commands.error { throw error }

        // Выводим название GPU, который выполнил ядро.
        print("GPU: \(gpu.name)")
        // Читаем строку из буфера до нулевого байта и выводим её в консоль.
        print(String(cString: output.contents().assumingMemoryBound(to: CChar.self)))
    }
}
