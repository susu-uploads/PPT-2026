import Foundation

@main
struct SequentialDirichlet {
    static func run(_ n: UInt32) {
        var total: UInt64 = 0
        let start = DispatchTime.now()
        for i in 1...n {
            total += UInt64(n / i)
        }
        let elapsed = DispatchTime.now().uptimeNanoseconds - start.uptimeNanoseconds

        print("D(\(n)) = \(total)")
        print(String(format: "Time = %.12f", Double(elapsed) / 1_000_000_000))
    }

    static func main() {
        let n: UInt32
        if CommandLine.arguments.count == 2 {
            n = UInt32(CommandLine.arguments[1])!
        } else if CommandLine.arguments.count == 1 {
            print("Введите N:")
            n = UInt32(readLine()!)!
        } else {
            print("Запуск: task-9-default-swift N")
            exit(2)
        }

        run(n)
    }
}
