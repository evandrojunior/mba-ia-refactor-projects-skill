const write = (stream, level, message) => stream.write(`[${level}] ${message}\n`);

module.exports = {
    info: (message) => write(process.stdout, 'INFO', message),
    warn: (message) => write(process.stderr, 'WARN', message),
    error: (message) => write(process.stderr, 'ERROR', message),
};
