// Объявляем ядро GPU, которое получает буфер output под номером 0.
kernel void HelloKernel(device char *output [[buffer(0)]]) {
    // Сохраняем приветствие в массиве символов с нулевым байтом в конце.
    const char message[] = "Hello world!";
    // Перебираем все байты строки, включая завершающий нулевой байт.
    for (unsigned i = 0; i < sizeof(message); ++i)
        // Копируем байт с индексом i в ту же позицию общего буфера.
        output[i] = message[i];
}
