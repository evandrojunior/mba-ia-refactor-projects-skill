const sqlite3 = require('sqlite3');

function createDatabase(filename = ':memory:') {
    const connection = new sqlite3.Database(filename);

    const direct = {
        run: (sql, params = []) => new Promise((resolve, reject) => {
            connection.run(sql, params, function onRun(error) {
                if (error) return reject(error);
                resolve({ lastID: this.lastID, changes: this.changes });
            });
        }),
        get: (sql, params = []) => new Promise((resolve, reject) => {
            connection.get(sql, params, (error, row) => (error ? reject(error) : resolve(row)));
        }),
        all: (sql, params = []) => new Promise((resolve, reject) => {
            connection.all(sql, params, (error, rows) => (error ? reject(error) : resolve(rows)));
        }),
    };

    // A conexão é única: toda operação entra na fila, para nenhuma se misturar a uma transação aberta.
    let queue = Promise.resolve();
    function enqueue(work) {
        const result = queue.then(work);
        queue = result.catch(() => {});
        return result;
    }

    return {
        run: (sql, params) => enqueue(() => direct.run(sql, params)),
        get: (sql, params) => enqueue(() => direct.get(sql, params)),
        all: (sql, params) => enqueue(() => direct.all(sql, params)),

        // `work` recebe o executor da transação e deve usar somente ele.
        transaction: (work) => enqueue(async () => {
            await direct.run('BEGIN IMMEDIATE');
            try {
                const value = await work(direct);
                await direct.run('COMMIT');
                return value;
            } catch (error) {
                await direct.run('ROLLBACK');
                throw error;
            }
        }),
    };
}

module.exports = { createDatabase };
