const { constants } = require('../config');

// Mock payment gateway. A card whose number starts with an accepted prefix
// (VISA = "4") is PAID; anything else is DENIED. Preserves the original
// behavior while centralizing the rule and using a named constant
// (AP-LOW-01 / AP-HIGH-02).
function evaluateCard(cardNumber) {
    const prefix = String(cardNumber).slice(0, 1);
    return constants.VALID_CARD_PREFIXES.includes(prefix)
        ? constants.PAID_STATUS
        : constants.DENIED_STATUS;
}

module.exports = { evaluateCard };
