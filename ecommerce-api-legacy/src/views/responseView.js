// Consistent JSON response helpers (View layer).
const responseView = {
    ok(res, data, statusCode = 200) {
        return res.status(statusCode).json(data);
    },
    error(res, message, statusCode = 500) {
        return res.status(statusCode).json({ error: message });
    },
};

module.exports = responseView;
